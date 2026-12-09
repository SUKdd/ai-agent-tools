把常量 `TIMEOUT` 从 `config.py` 抽到新文件 `constants.py`：

- 新建 `constants.py`，定义 `TIMEOUT = 30`。
- `config.py` 改为 `from constants import TIMEOUT`，文件里不得再直接写 `TIMEOUT = 30`。
- `config.TIMEOUT`、`config.RETRIES`、`config.describe()` 的对外行为必须保持不变。
