"""测三次运行在断连/撞满时的请求体体积，判断是否存在网关 context 上限。"""
import json
import pathlib

BASE = pathlib.Path(__file__).parent / "runs_extra"
RUNS = ["vec_flag_001", "vec_flag_001_r40", "vec_flag_001_r60"]


def body_at(rs, k):
    """近似重建：第 k 轮结束后、发起第 k+1 轮请求时的 messages 体积（字符数）。"""
    size = 0
    for r in rs[:k]:
        size += len(r.get("content") or "")
        size += len(r.get("reasoning_content") or "")
        for x in r["tool_calls"]:
            size += len(json.dumps(x["arguments"], ensure_ascii=False))
            size += min(8000, len(x.get("result") or ""))   # harness 截断到 8000
    return size


for name in RUNS:
    t = json.loads((BASE / name / "trace.json").read_text(encoding="utf-8"))
    rs = t["rounds"]
    last = len(rs)
    u = t["usage_total"]
    print("=" * 78)
    print("%s" % name)
    print("  轮数 %-4s 上限 %-4s finished=%-6s error_at_round=%s"
          % (last, t["max_rounds"], t["finished"], t.get("error_at_round")))
    print("  死因: %s" % (t.get("error") or "(无 error —— 撞满轮数正常结束)"))
    print("  token 总 %d | prompt %d | completion %d | p:c=%.1f:1"
          % (u["total_tokens"], u["prompt_tokens"], u["completion_tokens"],
             u["prompt_tokens"] / max(1, u["completion_tokens"])))
    print("  请求体体积增长（字符）:")
    for k in range(5, last + 1, 5):
        print("     R%-3d -> %9d 字符 (%.0f KB)" % (k, body_at(rs, k), body_at(rs, k) / 1024))
    print("     R%-3d -> %9d 字符 (%.0f KB)  <= 断连/结束时" % (last, body_at(rs, last), body_at(rs, last) / 1024))
    # prompt_tokens 增长（这是网关真实看到的）
    pt = [(r["round"], (r.get("usage") or {}).get("prompt_tokens", 0)) for r in rs]
    print("  网关侧 prompt_tokens 增长:")
    for rnd, v in pt[::5]:
        print("     R%-3d -> %9d" % (rnd, v))
    print("     R%-3d -> %9d  <= 最后一次成功请求" % (pt[-1][0], pt[-1][1]))
    print()
