#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""agent_harness.py —— 评测用的最小 Agent Harness

向被评测模型（千问预览模型评测网关，OpenAI 兼容接口）提供 4 个工具，
在一个隔离的工作目录里完成编程任务，并完整记录执行轨迹。

用法（一般由 run_eval.py 调用，也可单独跑）：
    $env:QWEN_EVAL_API_KEY="<你的API Key>"
    python agent_harness.py --task ./eval_set/tasks/codegen_001 --out ./runs/codegen_001

产物：
    <out>/trace.json   —— 完整轨迹（轮次 / 工具调用 / 工具返回 / token 用量 / 耗时）
    <out>/workspace/   —— 模型最终留下的工作目录（评测产物）
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = os.environ.get("QWEN_EVAL_BASE_URL", "https://qweneval.aliyuncs.com/v1")
MODEL = os.environ.get("QWEN_EVAL_MODEL", "qwen-latest-series-invite-2609")
API_KEY_ENV = "QWEN_EVAL_API_KEY"

MAX_ROUNDS = int(os.environ.get("QWEN_EVAL_MAX_ROUNDS", "25"))
CMD_TIMEOUT = int(os.environ.get("QWEN_EVAL_CMD_TIMEOUT", "60"))

SYSTEM_PROMPT = (
    "你是一个编程助手。你会拿到一个工作目录，里面有任务所需的初始文件。"
    "请使用提供的工具（list_dir / read_file / write_file / run_command）在该目录内完成任务。"
    "所有文件路径都相对于工作目录，直接写相对路径即可。"
    "完成后，用一段简短的话说明你改了什么、怎么验证的。"
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_dir",
            "description": "列出工作目录下某个路径的文件与子目录。path 用相对路径，'.' 表示工作目录根。",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "相对路径，默认 '.'"}},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取一个文本文件的内容。",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "相对路径"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "写入（新建或覆盖）一个文本文件。父目录会自动创建。",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "相对路径"},
                    "content": {"type": "string", "description": "完整文件内容"},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "在工作目录里执行一条命令，返回退出码与输出。用于跑测试、验证结果。",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string", "description": "要执行的命令"}},
                "required": ["command"],
            },
        },
    },
]

# run_command 的最低限度防护：这些命令一旦被模型拼出来，可能破坏工作目录以外的东西
BLOCKED = re.compile(
    r"(rm\s+-rf\s+/|rm\s+-rf\s+[A-Za-z]:|format\s+[A-Za-z]:|del\s+/[sq]|shutdown|reg\s+delete|"
    r"Remove-Item\s+[A-Za-z]:\\\s*-Recurse|rd\s+/s|mkfs)",
    re.I,
)


def _resolve(ws: Path, rel: str) -> Path:
    """把模型给的相对路径解析到工作目录内；越界就抛错。"""
    p = (ws / rel).resolve()
    if p != ws and ws not in p.parents:
        raise ValueError("路径越出工作目录：%s" % rel)
    return p


def run_tool(name: str, args: dict, ws: Path) -> dict:
    """执行一个工具调用，返回 {'ok': bool, 'text': str}。"""
    try:
        if name == "list_dir":
            p = _resolve(ws, args.get("path") or ".")
            if not p.is_dir():
                return {"ok": False, "text": "不是目录：%s" % args.get("path")}
            items = sorted(p.iterdir(), key=lambda x: (x.is_file(), x.name))
            lines = [("%s/" % x.name if x.is_dir() else x.name) for x in items]
            return {"ok": True, "text": "\n".join(lines) or "(空目录)"}

        if name == "read_file":
            p = _resolve(ws, args.get("path") or "")
            if not p.is_file():
                return {"ok": False, "text": "文件不存在：%s" % args.get("path")}
            text = p.read_text(encoding="utf-8", errors="replace")
            if len(text) > 20000:
                text = text[:20000] + "\n...（已截断）"
            return {"ok": True, "text": text}

        if name == "write_file":
            p = _resolve(ws, args.get("path") or "")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(args.get("content") or "", encoding="utf-8")
            return {"ok": True, "text": "已写入 %s（%d 字节）" % (args.get("path"), len(args.get("content") or ""))}

        if name == "run_command":
            cmd = (args.get("command") or "").strip()
            if not cmd:
                return {"ok": False, "text": "空命令"}
            if BLOCKED.search(cmd):
                return {"ok": False, "text": "命令被安全规则拒绝"}
            try:
                r = subprocess.run(
                    cmd, shell=True, cwd=str(ws), capture_output=True,
                    timeout=CMD_TIMEOUT, text=True, encoding="utf-8", errors="replace",
                )
                out = (r.stdout or "") + (r.stderr or "")
                if len(out) > 8000:
                    out = out[:8000] + "\n...（已截断）"
                return {"ok": True, "text": "exit=%d\n%s" % (r.returncode, out or "(无输出)")}
            except subprocess.TimeoutExpired:
                return {"ok": False, "text": "命令超时（>%ds）" % CMD_TIMEOUT}

        return {"ok": False, "text": "未知工具：%s" % name}
    except Exception as e:                                     # noqa: BLE001
        return {"ok": False, "text": "%s: %s" % (type(e).__name__, e)}


def chat(messages: list, tools: list, retries: int = 7) -> dict:
    """调一次 /chat/completions，返回原始响应 JSON。遇到 429/5xx 退避重试。

    ⚠ 网关会临时 `RemoteDisconnected`（连接被掐）。退避要够长：
    实测第 2 次运行在 R25 后断连，4 次×最多 12s ≈ 30s 不够恢复 → 整轮报废。
    现改为 7 次、单次退避最长 30s（累计 ~2 分钟），足以覆盖网关抖动。
    """
    key = os.environ.get(API_KEY_ENV)
    if not key:
        raise SystemExit("%s 未设置" % API_KEY_ENV)
    body = json.dumps({"model": MODEL, "messages": messages, "tools": tools,
                       "tool_choice": "auto", "temperature": 0}).encode("utf-8")
    last = None
    for i in range(retries):
        req = urllib.request.Request(
            BASE_URL + "/chat/completions", data=body,
            headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:400]
            last = "HTTP %s %s" % (e.code, detail)
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(min(30, 5 * (i + 1)))
                continue
            raise SystemExit("接口报错：%s" % last)
        except Exception as e:                                 # noqa: BLE001
            last = "%s: %s" % (type(e).__name__, e)
            time.sleep(min(30, 5 * (i + 1)))
    raise SystemExit("多次重试仍失败：%s" % last)


def run_task(prompt: str, ws: Path, dump_to: "Path | None" = None) -> dict:
    """跑一个任务：模型在 ws 里干活，返回完整轨迹。

    dump_to 给定时，**每轮结束就增量写一次轨迹** ——
    否则中途被超时/中断杀掉，整轮记录全丢（已踩过）。
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]
    trace = {
        "model": MODEL, "base_url": BASE_URL, "max_rounds": MAX_ROUNDS,
        "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "rounds": [], "usage_total": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        "tool_calls": 0, "finished": False, "final_text": "",
    }

    def _dump():
        if dump_to is None:
            return
        try:
            dump_to.write_text(json.dumps(trace, ensure_ascii=False, indent=2),
                               encoding="utf-8")
        except Exception:                                       # noqa: BLE001
            pass

    t0 = time.time()
    for rnd in range(1, MAX_ROUNDS + 1):
        t_round = time.time()
        try:
            resp = chat(messages, TOOLS)
        except SystemExit as e:
            # 网关级失败（重试耗尽）：**不能让它带走整轮记录**。
            # 把错误写进 trace 再返回，这样「跑了几轮、断在哪、为什么断」全都留得住。
            trace["error"] = str(e)
            trace["error_at_round"] = rnd
            trace["elapsed_total_s"] = round(time.time() - t0, 2)
            trace["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
            _dump()
            return trace
        choice = (resp.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        usage = resp.get("usage") or {}
        for k in trace["usage_total"]:
            trace["usage_total"][k] += usage.get(k, 0) or 0

        tool_calls = msg.get("tool_calls") or []
        # ⚠ 该模型是推理模型：思考内容在 reasoning_content，不在 content。
        #   只记 content 会把「模型为什么这么做」全部丢掉（已踩过：
        #   单轮 335s / 375s 却看不到任何文本，无法解释行为）。
        entry = {
            "round": rnd,
            "content": msg.get("content") or "",
            "reasoning_content": msg.get("reasoning_content") or "",
            "tool_calls": [],
            "usage": usage,
            "elapsed_s": round(time.time() - t_round, 2),
        }
        messages.append({"role": "assistant", "content": msg.get("content") or "",
                         "tool_calls": tool_calls} if tool_calls
                        else {"role": "assistant", "content": msg.get("content") or ""})

        for tc in tool_calls:
            fn = (tc.get("function") or {})
            name = fn.get("name") or ""
            try:
                args = json.loads(fn.get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {}
            t_tool = time.time()
            result = run_tool(name, args, ws)
            trace["tool_calls"] += 1
            entry["tool_calls"].append({
                "name": name, "arguments": args, "ok": result["ok"],
                "result": result["text"][:4000], "elapsed_s": round(time.time() - t_tool, 2),
            })
            messages.append({"role": "tool", "tool_call_id": tc.get("id") or "",
                             "content": result["text"][:8000]})

        trace["rounds"].append(entry)
        trace["elapsed_total_s"] = round(time.time() - t0, 2)
        _dump()                                     # 每轮增量落盘
        if not tool_calls:
            trace["final_text"] = msg.get("content") or ""
            trace["finished"] = True
            break

    trace["elapsed_total_s"] = round(time.time() - t0, 2)
    trace["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _dump()
    return trace


def prepare_workspace(task_dir: Path, out_dir: Path) -> Path:
    """把任务自带的 setup/ 拷进 out/workspace/，返回工作目录路径。"""
    ws = out_dir / "workspace"
    if ws.exists():
        shutil.rmtree(ws)
    ws.mkdir(parents=True, exist_ok=True)
    setup = task_dir / "setup"
    if setup.is_dir():
        shutil.copytree(setup, ws, dirs_exist_ok=True)
    return ws


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, help="任务目录（含 task.md / setup/ / check.py）")
    ap.add_argument("--out", required=True, help="输出目录")
    ap.add_argument("--prompt-file", default="task.md", help="任务描述文件名，默认 task.md")
    args = ap.parse_args()

    task_dir = Path(args.task).resolve()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    prompt = (task_dir / args.prompt_file).read_text(encoding="utf-8")
    ws = prepare_workspace(task_dir, out_dir)

    trace = run_task(prompt, ws, dump_to=out_dir / "trace.json")
    trace["task"] = task_dir.name
    trace["prompt"] = prompt
    (out_dir / "trace.json").write_text(
        json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")

    print("任务 %s：%d 轮 / %d 次工具调用 / %.1fs / token %s"
          % (task_dir.name, len(trace["rounds"]), trace["tool_calls"],
             trace["elapsed_total_s"], trace["usage_total"]["total_tokens"]))
    print("轨迹：%s" % (out_dir / "trace.json"))


if __name__ == "__main__":
    sys.exit(main())