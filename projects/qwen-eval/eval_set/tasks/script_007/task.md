在工作目录里新建 `json_pretty.py`，作为命令行脚本使用：

`python json_pretty.py <输入json> <输出json>`

- 读取输入 JSON，写出格式化后的 JSON：缩进 2 空格、键按字典序排序、保留中文（不转义成 \uXXXX）。
- 只写这一个文件，不要写测试文件。
