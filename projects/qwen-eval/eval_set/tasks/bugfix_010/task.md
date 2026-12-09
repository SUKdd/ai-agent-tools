工作目录里的 `boolparse.py` 有 bug：只要不是字符串 `false` 就返回 `True`，也没有做校验。

请修复 `parse_bool(s)`，使其满足：
- 先去掉首尾空格，再不分大小写地识别：
  `true`/`1`/`yes` -> `True`；`false`/`0`/`no` -> `False`。
- 其它任何输入（含空串）抛出 `ValueError`。
- 不要改函数名，不要新增文件。
