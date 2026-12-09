#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""run_eval.py —— 批量执行评测集

对 eval_set/tasks/ 下的每个任务：把 setup/ 拷进独立工作目录 → 让模型在目录里完成任务 →
跑该任务的 check.py 验收 → 保存轨迹与结果。

用法：
    $env:QWEN_EVAL_API_KEY="<你的API Key>"
    python run_eval.py                      # 跑全部
    python run_eval.py --only codegen_001,bugfix_001
    python run_eval.py --only bugfix         # 按类别前缀过滤
    python run_eval.py --limit 3

产物：
    runs/<任务>/trace.json    —— 完整轨迹
    runs/<任务>/result.json   —— 是否通过 + 验收输出
    runs/<任务>/workspace/    —— 模型最终的工作目录
    runs/summary.json         —— 本轮汇总
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_harness as H                                     # noqa: E402


def load_index(eval_dir: Path) -> dict:
    p = eval_dir / "index.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval-set", default="eval_set")
    ap.add_argument("--out", default="runs")
    ap.add_argument("--only", default=None, help="逗号分隔的任务 id 或类别前缀")
    ap.add_argument("--limit", type=int, default=0, help="最多跑几个（0=不限）")
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    eval_dir = (here / args.eval_set) if not Path(args.eval_set).is_absolute() else Path(args.eval_set)
    out_root = (here / args.out) if not Path(args.out).is_absolute() else Path(args.out)
    tasks_dir = eval_dir / "tasks"
    index = load_index(eval_dir)
    cat_of = {t["id"]: t.get("category", "") for t in index.get("tasks", [])}

    ids = sorted(p.name for p in tasks_dir.iterdir() if p.is_dir())
    if args.only:
        wanted = [x.strip() for x in args.only.split(",") if x.strip()]
        ids = [i for i in ids if i in wanted or any(i.startswith(w) for w in wanted)]
    if args.limit:
        ids = ids[:args.limit]
    if not ids:
        raise SystemExit("没有匹配的任务")

    print("本次要跑 %d 个任务：%s\n" % (len(ids), ", ".join(ids)))
    results = []
    t0 = time.time()
    for tid in ids:
        task_dir = tasks_dir / tid
        out_dir = out_root / tid
        out_dir.mkdir(parents=True, exist_ok=True)
        prompt = (task_dir / "task.md").read_text(encoding="utf-8")
        ws = H.prepare_workspace(task_dir, out_dir)

        print("== %s 开始 ==" % tid)
        try:
            trace = H.run_task(prompt, ws, dump_to=out_dir / "trace.json")
        except SystemExit as e:                                # 接口级错误，记下来继续
            print("  接口失败：%s" % e)
            results.append({"task": tid, "category": cat_of.get(tid, ""),
                            "passed": False, "error": str(e)})
            continue

        r = subprocess.run([sys.executable, str(task_dir / "check.py"), str(ws)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        passed = r.returncode == 0
        check_out = (r.stdout + r.stderr).strip()

        trace["task"] = tid
        trace["category"] = cat_of.get(tid, "")
        trace["passed"] = passed
        trace["check_output"] = check_out[:2000]
        (out_dir / "trace.json").write_text(
            json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "result.json").write_text(
            json.dumps({"task": tid, "category": trace["category"], "passed": passed,
                        "rounds": len(trace["rounds"]), "tool_calls": trace["tool_calls"],
                        "tokens": trace["usage_total"]["total_tokens"],
                        "elapsed_s": trace["elapsed_total_s"],
                        "check_output": check_out[:2000]}, ensure_ascii=False, indent=2),
            encoding="utf-8")

        results.append({"task": tid, "category": trace["category"], "passed": passed,
                        "rounds": len(trace["rounds"]), "tool_calls": trace["tool_calls"],
                        "tokens": trace["usage_total"]["total_tokens"],
                        "elapsed_s": trace["elapsed_total_s"]})
        print("  %s  轮数=%d 工具=%d token=%d 用时=%.1fs\n"
              % ("✅ 通过" if passed else "❌ 未通过", len(trace["rounds"]),
                 trace["tool_calls"], trace["usage_total"]["total_tokens"],
                 trace["elapsed_total_s"]))

    summary = {
        "run_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "model": H.MODEL,
        "total": len(results),
        "passed": sum(1 for r in results if r.get("passed")),
        "elapsed_total_s": round(time.time() - t0, 1),
        "results": results,
    }
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("完成：%d/%d 通过，用时 %.1fs" % (summary["passed"], summary["total"], summary["elapsed_total_s"]))
    print("汇总：%s" % (out_root / "summary.json"))


if __name__ == "__main__":
    main()