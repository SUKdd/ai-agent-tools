"""进度监控器：每 INTERVAL 秒给 trace.json 拍一次快照，追加到 progress_log.txt。

用途：长任务（60 轮上限）期间，随时能拿到完整进度时间线，不用反复手动查。
只在有变化时写行（轮数/交付物/finished/error），避免日志灌水。
"""
import json
import time
import pathlib
import sys

RUN_DIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("vec_flag_001_r60")
TRACE = RUN_DIR / "trace.json"
WS = RUN_DIR / "workspace"
LOG = pathlib.Path(__file__).parent / "progress_log.txt"
INTERVAL = 120
DELIVERABLE_EXT = (".svg", ".pdf", ".png", ".eps", ".emf")


def scan_deliverables():
    if not WS.exists():
        return []
    out = []
    for p in sorted(WS.iterdir()):
        if p.suffix.lower() in DELIVERABLE_EXT and p.name != "flag_lineart.png":
            out.append("%s(%dB)" % (p.name, p.stat().st_size))
    return out


def snapshot():
    if not TRACE.exists():
        return None
    try:
        t = json.loads(TRACE.read_text(encoding="utf-8"))
    except Exception:                                        # noqa: BLE001
        return None
    rs = t.get("rounds") or []
    u = t.get("usage_total") or {}
    return {
        "rounds": len(rs),
        "max": t.get("max_rounds"),
        "elapsed_min": round((t.get("elapsed_total_s") or 0) / 60, 1),
        "tokens": u.get("total_tokens", 0),
        "pc": round(u.get("prompt_tokens", 0) / max(1, u.get("completion_tokens", 0)), 1),
        "finished": t.get("finished"),
        "error": t.get("error"),
        "deliverables": scan_deliverables(),
        "last_think_s": round(rs[-1].get("elapsed_s", 0)) if rs else 0,
    }


def fmt(s):
    return "%s R%s/%s %.1f分 tok=%d p:c=%s:1 思考=%.0fs 交付物=%s%s" % (
        time.strftime("%H:%M:%S"), s["rounds"], s["max"], s["elapsed_min"],
        s["tokens"], s["pc"], s["last_think_s"],
        ",".join(s["deliverables"]) or "无",
        " | finished" if s["finished"] else "",
    )


def main():
    print("监控启动: %s  间隔 %ds  日志 %s" % (RUN_DIR, INTERVAL, LOG), flush=True)
    prev = None
    STALL_LIMIT = 25 * 60        # trace.json 超过 25 分钟没动 = harness 进程疑似已死
    while True:
        s = snapshot()
        if s is None:
            print("%s (trace.json 尚未生成)" % time.strftime("%H:%M:%S"), flush=True)
        else:
            key = (s["rounds"], tuple(s["deliverables"]), s["finished"], s["error"])
            if key != prev:
                line = fmt(s)
                print(line, flush=True)
                with LOG.open("a", encoding="utf-8") as f:
                    f.write(line + "\n")
                prev = key
            if s["finished"] or s["error"] or s["rounds"] >= (s["max"] or 0):
                print("*** 运行结束（finished=%s error=%s rounds=%s/%s）监控退出 ***"
                      % (s["finished"], s["error"], s["rounds"], s["max"]), flush=True)
                break
            # 停滞检测：第 2 次运行就是被网关掐死的，harness 可能不写 error 就退出。
            # 单轮最长实测 590s，留足余量到 25 分钟。
            age = time.time() - TRACE.stat().st_mtime
            if age > STALL_LIMIT:
                line = "%s ⚠ trace.json 已 %.0f 分钟未更新（停在 R%d）→ harness 进程疑似已死，监控退出" % (
                    time.strftime("%H:%M:%S"), age / 60, s["rounds"])
                print(line, flush=True)
                with LOG.open("a", encoding="utf-8") as f:
                    f.write(line + "\n")
                break
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
