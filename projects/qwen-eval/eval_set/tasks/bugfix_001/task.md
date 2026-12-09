工作目录里有一个 `stats.py`，里面的 `median(nums)` 有 bug，请修复。

要求（修好后 `python test_stats.py` 必须能通过）：
- `median(nums)` 返回一组数字的中位数，函数签名不能改。
- 奇数个元素取中间那个；偶数个元素取中间两个的平均值。
- 传入空列表时抛 `ValueError`。
- 不要修改 `test_stats.py`，只改 `stats.py`。