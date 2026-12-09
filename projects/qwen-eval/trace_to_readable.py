#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""trace_to_readable.py —— 把 trace.json 渲染成人类可读的 trace_readable.md

sanitize_trace.py 会在脱敏 trace.json 的同时，把同目录的 trace_readable.md
一并脱敏成 trace_readable_sanitized.md。所以先跑本脚本产出可读版，再跑脱敏。

用法：
    python trace_to_readable.py runs/codegen_001/trace.json
    python trace_to_readable.py runs/*/trace.json
"""
import json
import sys
from pathlib import Path


def render(trace: dict) -> str:
    L = []
    L.append("# 执行轨迹（人类可读版）\n")
    L.append("- 任务：`%s`（%s）" % (trace.get("task", "?"), trace.get("category", "?")))
    L.append("- 模型：`%s`" % trace.get("model", "?"))
    L.append("- 开始时间：%s" % trace.get("started_at", "?"))
    L.append("- 总轮数：%d" % len(trace.get("rounds", [])))
    L.append("- 工具调用次数：%d" % trace.get("tool_calls", 0))
    L.append("- 总耗时：%.1fs" % trace.get("elapsed_total_s", 0))
    u = trace.get("usage_total", {})
    L.append("- token：prompt=%s / completion=%s / total=%s" %
             (u.get("prompt_tokens", 0), u.get("completion_tokens", 0), u.get("total_tokens", 0)))
    L.append("- 是否正常结束：%s\n" % trace.get("finished", False))

    for r in trace.get("rounds", []):
        L.append("## 第 %d 轮（%.1fs，token %s）" % (r.get("round", 0), r.get("elapsed_s", 0),
                                                   (r.get("usage") or {}).get("total_tokens", 0)))
        content = (r.get("content") or "").strip()
        if content:
            L.append("\n**模型输出：**\n")
            L.append("```\n%s\n```" % content)
        for tc in r.get("tool_calls", []):
            L.append("\n**工具调用：`%s`**" % tc.get("name"))
            L.append("\n参数：\n```json\n%s\n```" % json.dumps(tc.get("arguments"), ensure_ascii=False, indent=2))
            L.append("\n结果（%s，%.1fs）：\n```\n%s\n```" %
                     ("成功" if tc.get("ok") else "失败", tc.get("elapsed_s", 0), tc.get("result", "")))
        L.append("")
    if trace.get("final_text"):
        L.append("## 模型收尾说明\n")
        L.append("```\n%s\n```" % trace["final_text"])
    return "\n".join(L)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("用法：python trace_to_readable.py <trace.json> [更多 trace.json ...]")
    for arg in sys.argv[1:]:
        src = Path(arg)
        trace = json.loads(src.read_text(encoding="utf-8"))
        dst = src.with_name("trace_readable.md")
        dst.write_text(render(trace), encoding="utf-8")
        print("已生成 %s" % dst)


if __name__ == "__main__":
    main()