#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""score.py —— 评测评分

主指标：通过率（check.py 退出码为 0 视为通过）。
同时按任务类型拆分，并统计每题的轮数 / 工具调用次数 / token 用量。

用法：
    python score.py                 # 读 runs/ 下的结果
    python score.py --runs ./runs
    python score.py --json          # 只输出 JSON

产物：runs/score_report.json
"""
import argparse
import json
from pathlib import Path


def load_results(runs_dir: Path) -> list:
    out = []
    for d in sorted(p for p in runs_dir.iterdir() if p.is_dir()):
        f = d / "result.json"
        if not f.is_file():
            continue
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except Exception:                                       # noqa: BLE001
            continue
    return out


def avg(nums) -> float:
    nums = [n for n in nums if isinstance(n, (int, float))]
    return round(sum(nums) / len(nums), 2) if nums else 0.0


def group(rows: list) -> dict:
    g = {}
    for r in rows:
        c = r.get("category") or "(未分类)"
        g.setdefault(c, []).append(r)
    return g


def summarize(rows: list) -> dict:
    passed = [r for r in rows if r.get("passed")]
    return {
        "n": len(rows),
        "passed": len(passed),
        "pass_rate": round(len(passed) / len(rows), 4) if rows else 0.0,
        "avg_rounds": avg([r.get("rounds") for r in rows]),
        "avg_tool_calls": avg([r.get("tool_calls") for r in rows]),
        "avg_tokens": avg([r.get("tokens") for r in rows]),
        "avg_elapsed_s": avg([r.get("elapsed_s") for r in rows]),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--json", action="store_true", help="只打印 JSON")
    args = ap.parse_args()

    runs_dir = Path(args.runs)
    if not runs_dir.is_dir():
        raise SystemExit("找不到结果目录：%s（先跑 run_eval.py）" % runs_dir)

    rows = load_results(runs_dir)
    if not rows:
        raise SystemExit("没有结果文件（%s/*/result.json）" % runs_dir)

    overall = summarize(rows)
    by_cat = {c: summarize(v) for c, v in sorted(group(rows).items())}
    report = {
        "primary_metric": "通过率",
        "overall": overall,
        "by_category": by_cat,
        "failed_tasks": [r["task"] for r in rows if not r.get("passed")],
    }

    (runs_dir / "score_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    print("主指标：通过率 = %d/%d = %.1f%%\n"
          % (overall["passed"], overall["n"], overall["pass_rate"] * 100))
    print("%-14s %5s %5s %8s %10s %10s %10s" %
          ("任务类型", "题数", "通过", "通过率", "平均轮数", "平均工具调用", "平均token"))
    print("-" * 72)
    for c, s in by_cat.items():
        print("%-14s %5d %5d %7.1f%% %10.2f %10.2f %10.0f" %
              (c, s["n"], s["passed"], s["pass_rate"] * 100,
               s["avg_rounds"], s["avg_tool_calls"], s["avg_tokens"]))
    print("-" * 72)
    print("%-14s %5d %5d %7.1f%% %10.2f %10.2f %10.0f" %
          ("合计", overall["n"], overall["passed"], overall["pass_rate"] * 100,
           overall["avg_rounds"], overall["avg_tool_calls"], overall["avg_tokens"]))
    if report["failed_tasks"]:
        print("\n未通过：%s" % "、".join(report["failed_tasks"]))
    print("\n报告：%s" % (runs_dir / "score_report.json"))


if __name__ == "__main__":
    main()