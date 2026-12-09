"""最小链路验证：调用千问预览模型评测网关（OpenAI 兼容接口）。

用法：
    $env:QWEN_EVAL_API_KEY="mdp-xxxxxxxx"
    python smoke_test.py
"""
import json
import os
import urllib.error
import urllib.request

BASE_URL = "https://qweneval.aliyuncs.com/v1"
MODEL = "qwen-latest-series-invite-2609"

key = os.environ.get("QWEN_EVAL_API_KEY")
if not key:
    raise SystemExit("QWEN_EVAL_API_KEY 未设置")

body = json.dumps({
    "model": MODEL,
    "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
}).encode("utf-8")

req = urllib.request.Request(
    BASE_URL + "/chat/completions",
    data=body,
    headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
    },
)

try:
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    print("HTTP 200")
    print("content:", data["choices"][0]["message"]["content"])
    print("usage:", data.get("usage"))
except urllib.error.HTTPError as e:
    print("HTTP", e.code)
    print(e.read().decode("utf-8", "replace"))
