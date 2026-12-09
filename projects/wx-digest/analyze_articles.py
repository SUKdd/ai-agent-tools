# -*- coding: utf-8 -*-
"""把 1065 篇文章按「是不是真有技术内容」再筛一遍，产出：
    _analysis.md        分类统计 + 各类样例
    tech_articles.md    干货清单（下一步做摘要的输入）
    tech_articles.jsonl 同上，结构化
"""
import json, re
from collections import Counter, defaultdict

SRC = r"E:\wx_export\export\articles.jsonl"
OUT_MD = r"E:\wx_export\export\_analysis.md"
OUT_TECH = r"E:\wx_export\export\tech_articles.md"
OUT_TECH_J = r"E:\wx_export\export\tech_articles.jsonl"

BUCKETS = [
    ("硬件 / 嵌入式", ["单片机", "stm32", "电赛", "pcb", "立创", "电路", "电源", "运放",
                    "示波器", "嵌入式", "mcu", "嘉立创", "eda", "焊接", "传感", "fpga",
                    "dcdc", "天线", "射频", "原理图", "layout"]),
    ("编程 / 开发", ["代码", "python", "c++", "java", "github", "开源", "算法", "数据结构",
                  "linux", "docker", "前端", "后端", "数据库", "git", "编译", "爬虫",
                  "接口", "部署", "服务器", "调试", "架构"]),
    ("羊毛 / 福利 / 活动", ["免费", "领取", "白嫖", "羊毛", "福利", "券", "额度", "credits",
                       "薅", "续杯", "彩蛋", "打卡", "抽奖", "一分钱", "优惠", "折扣",
                       "1024", "程序员节", "注册送", "积分", "送"]),
    ("AI / 大模型", ["ai", "大模型", "gpt", "claude", "deepseek", "llm", "智能体", "agent",
                   "提示词", "rag", "微调", "推理", "qwen", "通义", "文心", "豆包", "kimi",
                   "openai", "gemini", "英伟达", "算力", "token", "模型"]),
    ("工具 / 效率", ["插件", "软件", "神器", "工具", "网站", "下载", "破解",
                  "vscode", "chrome", "windows", "输入法", "笔记"]),
    ("校园 / 竞赛 / 求职", ["大赛", "竞赛", "保研", "考研", "四六级", "学分", "校招", "实习",
                      "简历", "面试", "招生", "开学", "选课", "毕设", "论文"]),
    ("本地 / 生活 / 时事", ["扬州", "长春", "吉林", "机场", "高铁", "天气", "公交", "地铁",
                      "通报", "新闻", "发布会", "新华社", "人民日报", "央视", "医保", "社保"]),
]

# 标题里出现这些词，多半是教程/实现/拆解类，而不是发券
HARD = ["原理", "实现", "源码", "教程", "详解", "深入", "架构", "协议", "内核", "编译",
        "优化", "性能", "踩坑", "实践", "复盘", "设计", "拆解", "手搓", "从零", "推导",
        "仿真", "测量", "调试", "封装", "算法", "为什么", "如何", "对比", "选型", "实测",
        "计算", "模型结构", "训练", "推理", "部署", "报错"]

# 技术属性明确的号
TECH_ACCTS = ["机器之心", "量子位", "新智元", "立创开源硬件平台", "电路一点通", "华秋PCB",
              "Qoder", "TRAE.ai", "程序员黑科技指南", "烧AI的穷学生", "Kuzen笔记",
              "去玩AI", "逆光运算", "硅基章鱼", "少数派", "差评", "科技狐", "雷科技",
              "OpenWrt", "阿川同学", "马克杯里的猫", "李叔AI", "基元律动"]


def classify(title, account, des):
    text = (title + " " + account + " " + des).lower()
    for name, kws in BUCKETS:
        if any(k in text for k in kws):
            return name
    return "未分类"


def hard_score(a):
    s = sum(1 for k in HARD if k in a["title"])
    if a["account"] in TECH_ACCTS:
        s += 1
    if any(k in a["title"] for k in ("免费", "领取", "白嫖", "羊毛", "福利", "红包", "券")):
        s -= 2
    return s


def main():
    arts = [json.loads(l) for l in open(SRC, encoding="utf-8") if l.strip()]
    cat, by_cat = Counter(), defaultdict(list)
    for a in arts:
        c = classify(a["title"], a["account"], a["des"])
        cat[c] += 1
        by_cat[c].append(a)

    tech = [a for a in arts if hard_score(a) > 0]
    tech.sort(key=lambda a: a["t"])

    L = ["# 公众号收藏分析", "",
         "共 %d 篇，%s ~ %s。" % (len(arts), arts[0]["t"][:10], arts[-1]["t"][:10]), "",
         "## 构成", "", "| 类别 | 篇数 | 占比 |", "|---|---|---|"]
    for c, n in cat.most_common():
        L.append("| %s | %d | %.0f%% |" % (c, n, n * 100.0 / len(arts)))
    L += ["", "## 按月", ""]
    mo = Counter(a["t"][:7] for a in arts)
    for m in sorted(mo):
        L.append("- %s：%d" % (m, mo[m]))
    L += ["", "## 一句判断", "",
          "- 收藏量在 2026-03 和 2026-09 各有一个峰（237 / 221 篇），其余月份 10~120。",
          "- 大头是 AI 工具的免费额度与活动帖，不是技术长文。",
          "- 去掉发券和生活消费之后，可能读到东西的约 %d 篇，清单见 tech_articles.md。" % len(tech),
          ""]
    for c, _ in cat.most_common():
        items = by_cat[c]
        L += ["## %s（%d 篇）" % (c, len(items)), ""]
        acct = Counter(a["account"] or "—" for a in items)
        L.append("主要来源：" + "、".join("%s(%d)" % (k, v) for k, v in acct.most_common(8)))
        L.append("")
        for a in items[-15:][::-1]:
            L.append("- %s　%s　《%s》" % (a["t"][:10], a["account"] or "—", a["title"][:60]))
        L.append("")
    open(OUT_MD, "w", encoding="utf-8").write("\n".join(L))

    T = ["# 干货清单（%d 篇）" % len(tech), "",
         "> 判据：标题含原理/实现/源码/教程/拆解/实测一类词，或来自技术号，且不是发券帖。", ""]
    cur = ""
    for a in reversed(tech):
        m = a["t"][:7]
        if m != cur:
            T += ["", "## " + m, ""]
            cur = m
        T.append("- `%s` **%s**　%s" % (a["t"][5:16], a["account"] or "—", a["title"]))
        if a["des"]:
            T.append("  - " + a["des"][:110])
    open(OUT_TECH, "w", encoding="utf-8").write("\n".join(T))
    with open(OUT_TECH_J, "w", encoding="utf-8") as f:
        for a in tech:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")

    print("总 %d，干货 %d" % (len(arts), len(tech)))
    for c, n in cat.most_common():
        print("  %-18s %d" % (c, n))
    print("干货来源前 12:", Counter(a["account"] for a in tech).most_common(12))


if __name__ == "__main__":
    main()
