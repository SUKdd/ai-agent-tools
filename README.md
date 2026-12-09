# ai-agent-tools

AI 与 Agent 周边工具：评测流水线、API 网关代理、技能包、公众号摘要、视频字幕下载。

| 项目 | 说明 | 版本 | 分支 |
|---|---|---|---|
| [模型评测流水线](projects/qwen-eval) | 评测网关、打分、trace 脱敏与可读化、结果截图，含冒烟测试 | `v1` | — |
| [trae2api 网关](projects/trae2api) | Go 编写的 OpenAI 兼容网关，含 Docker 部署、额度查询与配置样例 | `v1` | — |
| [trae2api 启动器](projects/trae2api-launcher) | Windows 启动脚本与本地配置 | `v1` | — |
| [刷课技能包](projects/wk-skill) | Node 技能运行时：配置、守护进程、示例脚本 | `v1` | — |
| [公众号文章摘要](projects/wx-digest) | 抓取、分析、生成简报的三段式脚本 | `v1` | — |
| [课程视频下载与双语字幕](projects/youtube-ee-download) | 批量下载、字幕对齐、双语 ASS 合成与烧录 | `v1` | — |

文本文件 612 个，图片 1 张。

> 密钥、Cookie 与会话令牌在入库前已剔除或替换为 `<REDACTED>`。
