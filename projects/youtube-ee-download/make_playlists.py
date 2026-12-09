# -*- coding: utf-8 -*-
"""为 E 盘各精选包生成推荐播放顺序 .m3u"""
from pathlib import Path

ROOT = Path("E:/")


def pick(folder: Path, keywords):
    """按关键词顺序在目录树里挑 mp4（每个关键词取第一个匹配，避免重复）。"""
    if not folder.exists():
        return []
    files = list(folder.rglob("*.mp4"))
    files = [f for f in files if ".f" not in f.stem[-6:] or "f39" not in f.name]
    # 过滤明显是分片残留
    files = [f for f in files if ".part" not in f.name.lower() and ".temp" not in f.name.lower()]
    used = set()
    ordered = []
    for kw in keywords:
        for f in files:
            if f in used:
                continue
            if kw in f.name:
                used.add(f)
                ordered.append(f)
                break
    # 补上未匹配到的剩余文件
    for f in files:
        if f not in used:
            ordered.append(f)
    return ordered


def write_m3u(path: Path, items, title):
    lines = ["#EXTM3U", "# " + title]
    for p in items:
        lines.append("#EXTINF:-1," + p.stem)
        lines.append(str(p))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", path, "items", len(items))


# --- 高数与信号 ---
math_dir = ROOT / "YouTube精选_高数与信号基础_20260920"
math_order = [
    "01_什么是数列",
    "02_数列极限",
    "03_数列收敛",
    "04_单调有界",
    "05_常见数列极限",
    "06_递推数列",
    "07_离散时间信号",
    "08_单位脉冲",
    "09_序列的卷积",
    "10_差分方程",
    "11_序列的频域",
    "12_二重积分是什么",
    "13_直角坐标",
    "14_积分区域",
    "15_交换积分次序",
    "16_极坐标二重积分",
    "17_二重积分应用",
    "18_二重积分例题",
    "19_数项级数",
    "20_几何级数",
    "21_级数收敛",
    "22_幂级数",
    "23_傅里叶级数",
]
items = pick(math_dir, math_order)
write_m3u(math_dir / "推荐播放顺序.m3u", items,
          "高数与信号基础：数列→离散序列→二重积分→级数")

# --- 认知提升 ---
cog = ROOT / "YouTube精选_认知提升_20260920"
cog_order = [
    "01_复利", "02_指数基金", "03_个人预算", "04_风险",
    "01_如何高效学习", "02_批判性思维", "03_费曼", "04_系统", "05_认知偏差",
    "01_情绪智力", "02_积极倾听", "03_非暴力", "04_如何处理冲突", "05_同理心",
    "01_睡眠", "02_长寿", "03_有氧", "04_饮食", "05_压力", "06_习惯",
    "01_深度工作", "02_极简", "03_时间管理", "04_心流", "05_意义",
    "01_逻辑论证", "02_常见逻辑谬误", "03_哲学在问", "83_认识论", "84_科学哲学",
    "85_伦理", "86_工程师伦理", "87_思想实验", "88_斯多葛", "89_存在主义",
]
items = pick(cog, cog_order)
write_m3u(cog / "推荐播放顺序.m3u", items,
          "认知提升：财商→学习思维→情商→健康→生活→哲学")

# --- 自然荒野 ---
nat = ROOT / "YouTube精选_自然与荒野_20260917"
nat_order = [
    "01_", "02_", "03_", "04_", "05_",
    "06_", "07_", "08_",
    "09_", "10_", "11_", "12_", "13_", "14_",
    "15_", "16_", "17_", "18_",
    "19_", "20_", "21_", "22_",
]
# 自然：按文件名序号即可（分类已编号）
items = sorted([f for f in nat.rglob("*.mp4") if ".part" not in f.name.lower()],
               key=lambda p: p.name)
write_m3u(nat / "推荐播放顺序.m3u", items,
          "自然与荒野：纪录片→求生→旅行→露营→动物（按序号）")

# --- 专业补充 ---
e1 = ROOT / "YouTube精选_电子信息_补充_20260917"
e1_order = [
    "01_概率", "02_随机信号", "03_电磁场", "04_天线",
    "05_运放", "06_反馈", "07_数字滤波", "08_采样",
    "09_调制", "10_香农", "11_单片机", "12_总线",
    "13_示波器", "14_PCB", "15_焊接", "16_二极管", "17_MOSFET",
    "18_如何读", "19_电子信息就业",
]
items = pick(e1, e1_order)
write_m3u(e1 / "推荐播放顺序.m3u", items,
          "电子信息补充：信号→电路→通信→实践→器件→职业")

# --- 专业进阶 ---
e2 = ROOT / "YouTube精选_电子信息_进阶_20260917"
e2_order = [
    "01_根轨迹", "02_伯德图", "03_状态空间",
    "04_麦克斯韦", "05_电磁波", "06_传输线",
    "07_OFDM", "08_纠错", "09_数字通信",
    "10_FPGA", "11_流水线", "12_计算机体系",
    "13_信号完整性", "14_高速差分",
    "15_开关电源", "16_Buck",
    "17_中断", "18_SPI",
    "19_神经网络",
]
items = pick(e2, e2_order)
write_m3u(e2 / "推荐播放顺序.m3u", items,
          "电子信息进阶：控制→电磁→通信→体系结构→SI/电源→嵌入式→AI")

print("all m3u done")
