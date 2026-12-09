# -*- coding: utf-8 -*-
"""用小牛内置 faster_whisper(GPU) 转写视频英文语音 -> SRT
模型已放 D 盘小牛模型库，不再往 C 盘下载。改 VIDEO 路径即可转写其他视频。"""
import os, time
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7897"
os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7897"
os.environ["ALL_PROXY"] = "http://127.0.0.1:7897"
from faster_whisper import WhisperModel

VIDEO = r"E:\YouTube精选_课程考点补充_20260930\08_DSP_z变换与FFT\24_FFT蝶形运算详解_RioJKiSBlyg.mp4"
SRT = VIDEO.replace(".mp4", ".en.srt")
MODEL_DIR = r"D:/Download/小牛视频翻译GPU版本CUDA129/tools/my_models/hub/models--Systran--faster-whisper-medium.en/snapshots/a29b04bd15381511a9af671baec01072039215e3"

print("loading model (D盘本地) ...", flush=True)
t0 = time.time()
model = WhisperModel(MODEL_DIR, device="cuda", compute_type="float16")
print(f"model ready in {time.time()-t0:.0f}s", flush=True)

print("transcribing (GPU)...", flush=True)
t0 = time.time()
segments, info = model.transcribe(VIDEO, language="en", vad_filter=True)

def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")

n = 0
with open(SRT, "w", encoding="utf-8") as f:
    for seg in segments:
        n += 1
        f.write(f"{n}\n{ts(seg.start)} --> {ts(seg.end)}\n{seg.text.strip()}\n\n")
        if n % 25 == 0:
            print(f"  {n} cues [{seg.end:.0f}s/{info.duration:.0f}s]", flush=True)
print(f"DONE {n} cues, {time.time()-t0:.0f}s, duration={info.duration:.0f}s -> {SRT}", flush=True)
