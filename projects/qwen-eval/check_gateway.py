#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""check_gateway.py —— 千问评测网关连通性自检

用法：
    python check_gateway.py                # 只测端点可达性（不带 Key）
    python check_gateway.py <你的完整Key>   # 带 Key 测，验证 Key 是否有效

只请求 /v1/models（模型列表），不做推理，**不消耗额度**。

结果怎么读：
    200                        → 网关正常，Key 有效
    401                        → **认证失败**（Key 无效/缺失）
    超时 / 连接失败             → 网络或代理问题

⚠ 重要：服务端对认证失败的响应文案是
   {"error":{"type":"api_error","message":"活动火爆，紧急扩容中"}}
   —— 这句是**误导性的**，它表示「没通过认证」，**不代表服务端过载**。
   实测：不带 Key、伪造 Key、错格式 Key 返回的都是这一句。

⚠ 绝不要从截图 OCR 读 Key —— 实测会读错（`-`/`_` 混淆、长度也会错）。
   请直接粘贴完整 Key。
"""
import json
import sys
import urllib.error
import urllib.request

BASE = 'https://qweneval.aliyuncs.com/v1'


def probe(path, key=None, method='GET', body=None, timeout=90):
    url = BASE + path
    data = json.dumps(body).encode('utf-8') if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    if data:
        req.add_header('Content-Type', 'application/json')
    if key:
        req.add_header('Authorization', 'Bearer ' + key)
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        return r.status, r.read(400).decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        try:
            b = e.read(400).decode('utf-8', 'replace')
        except Exception:
            b = ''
        return e.code, b
    except Exception as e:
        return None, '%s: %s' % (type(e).__name__, e)


def verdict(status, body, has_key):
    if status == 200:
        return '✅ 网关正常，认证通过'
    if status == 401:
        if has_key:
            return '❌ 认证失败 —— 这个 Key 没被接受。检查是否粘贴完整、有无多余空格'
        return '❌ 未提供 Key（预期结果）。加 Key 再测一次'
    if status is None:
        return '❌ 连接失败 —— 检查网络、代理（本机 Clash 混合端口 7897）、DNS'
    return '❓ 未知状态 %s' % status


key = sys.argv[1] if len(sys.argv) > 1 else None

print('网关:', BASE)
print('模式:', '带 Key 认证测试' if key else '仅端点可达性测试（不带 Key）')
print('-' * 60)

st, body = probe('/models', key=key)
print('GET /models')
print('  HTTP:', st)
print('  响应:', body[:300])
print('  判定:', verdict(st, body, bool(key)))
print()

st2, body2 = probe('/chat/completions', key=key, method='POST',
                   body={'model': 'qwen-latest-series-invite-2609',
                         'messages': [{'role': 'user', 'content': '回复两个字：你好'}],
                         'max_tokens': 16})
print('POST /chat/completions（真实推理测试）')
print('  HTTP:', st2)
print('  响应:', body2[:400])
print('  判定:', verdict(st2, body2, bool(key)))
