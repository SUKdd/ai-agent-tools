---
name: chaoxing-suite
description: "Use when doing anything on 超星/学习通 (Chaoxing) or 雨课堂 (yuketang) — 学习通: 刷课/视频任务点, 章节测验, 作业(单选/多选/判断/填空/计算/简答), 手写体生成与手写作答, 编程题运行与截图, 考试与重考; 雨课堂: 课程目录/进度, 真实播放刷课, 作业抓题+字体解密, 客观题自动提交. via Chrome DevTools Protocol on Edge. Triggers: 学习通, 超星, 雨课堂, 雨课堂作业, 刷课, 作业, 测验, 考试, 手写, 编程题, mooc1.chaoxing.com, yuketang.cn."
---

# 学习通 & 雨课堂 全能助手（刷课 / 测验 / 作业 / 手写 / 编程 / 考试）

通过 Edge 的 Chrome DevTools Protocol (CDP, 端口 9222) 自动完成学习通课程：视频自动播放与切换、视频内弹题作答、章节测验答题提交、**作业答题与暂时保存**、考试答题与重考循环。**可移植**：新机器只需运行 setup.ps1 生成 config.json 并填入课程 URL。

## 0. 怎么用（用户视角）

把下面这类话直接告诉模型，模型会自动加载本 skill 并走对应流程：

| 你想做的事 | 直接这样说 |
|---|---|
| 刷完课程视频 | 「帮我把《最优化方法》的课刷完」 |
| 做章节测验 | 「把第 3 章的测验做了」 |
| 做作业的选择/判断题 | 「第七次作业的选择题做了，做完点暂时保存」 |
| 计算题/简答题 | 「第 9 题用我的字迹手写一份答案贴上去」 |
| 换手写字体/调手感 | 「打开手写工作台，我想换字体、调潦草度」 |
| 编程题（要程序和结果截图） | 「第 11 题要交程序和运行结果，你写代码跑一下贴进去」 |
| 考试 | 「把这次考试做了，刷到满分为止」 |

模型会自动完成：找课程 → 打开作业/测验 → 抽取题目 → 作答（选择点击 / 手写贴图 / 代码运行截图）
→ 暂时保存或提交 → 刷新页面复核。

首次准备：Edge 已登录学习通；Node ≥ 20.11；手写与编程截图需要 Python 3
（脚本首次运行会自动 `pip install handrightbeta pillow` 并下载手写字体）。

## 1. 环境准备

- Windows + Node.js ≥ 20.11（`import.meta.dirname`；内置 WebSocket/fetch，无依赖）
- Edge 已登录学习通
- （仅手写作答需要）Python 3 + `pip install handrightbeta pillow`；手写字体首次运行自动从
  [handwriting-web](https://github.com/14790897/handwriting-web) 下载到 `scripts/handwriting/fonts/`

### 1.1 首次配置（新机器）

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1   # 检测 Node/Edge，生成 scripts/config.json
# 编辑 config.json，填写 courseUrl（你的课程播放页 URL），workdir 默认 %TEMP%\opencode\xxt_shuake
```

config.json 字段：`port`(默认9222), `edgePath`, `userDataDir`, `workdir`, `courseUrl`。
所有脚本（watch.mjs 与 exam/*.mjs）从同目录或上一级目录的 config.json 读取配置，无配置文件时用合理默认值。

### 1.2 启动 Edge（关键：默认 profile 会忽略调试端口）

Edge 的默认 profile **不生效** `--remote-debugging-port`。必须先关闭所有 Edge 进程，用 **junction 指向真实 User Data**（保留登录态），再启动（start.ps1 已封装）：

```powershell
Get-Process msedge -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 3
New-Item -ItemType Junction -Path "$env:TEMP\opencode\xxt_shuake\edge_junction" -Target $cfg.userDataDir
Start-Process $cfg.edgePath -ArgumentList "--remote-debugging-port=9222","--remote-allow-origins=*","--user-data-dir=<junction>","--restore-last-session",$cfg.courseUrl
# 验证: Invoke-WebRequest http://127.0.0.1:9222/json/version 返回 200
```

注意：`--remote-allow-origins=*` 必须有；启动后约 5-10 秒端口才就绪。

## 2. 文件与协议

脚本位于 `scripts/`（与 config.json 同目录）。运行目录 = config.json 的 `workdir`（默认 `%TEMP%\opencode\xxt_shuake`，脚本会自动创建）。

- `scripts/shuake.js` — 注入课程页的刷课脚本（视频自动播放/倍速/切节/保活）
- `scripts/watch.mjs` — 常驻 CDP 监控（2.5s 轮询 + MutationObserver），处理视频弹题与章节测验
- `scripts/exam/` — 考试专用脚本
- `scripts/quiz/` — 章节测验独立小脚本流程（每个脚本只做一件事、用完即退；watch.mjs 跑不动或需要人工控制时用，见 4.2）
- `scripts/homework/` — 作业独立小脚本流程（列表 → 扫描 → 作答 → 暂时保存 → 校验，见 4.4）
- `scripts/handwriting/` — 手写作答（文本 → 手写体 PNG → 上传学习通 → 插入计算题/简答题编辑器，见 4.5）
- `scripts/handwriting/studio.mjs` — **手写工作台**：本地网页界面，选字体/调字号墨色潦草度并实时预览，见 4.6
- `scripts/coding/` — 编程题：识别 → 写码运行 → 代码/结果截图 → 贴进答题框，见 4.7

### 2.1 答案文件协议（人机协作）

监控脚本**不做智力判断**，只做机械操作。正确答案由 AI 提供，通过 JSON 文件交换：

| 文件 | 内容 | 用途 |
|---|---|---|
| `quiz-questions.json` | 提取的测验题目数组 | 脚本写，AI 读 |
| `quiz-answers.json` | `{qid: "A"}` 或 `{qid: ["A","B"]}` | AI 写，脚本消费后改名 `.used-*` |
| `vq-question.json` | 视频弹题 {id,stem,options} | 脚本写，AI 读 |
| `vq-answers.json` | 字符串 `"B"` 或 `{answer:"B"}` | AI 写，脚本消费 |
| `homework-questions.json` | 作业题目数组（含 LaTeX） | 脚本写，AI 读 |
| `homework-answers.json` | `{qid:"A"}` / `{qid:["A","C","D"]}` / 判断 `"true"`\|`"false"` | AI 写，脚本消费后改名 `.used-*` |
| `handwriting-answers.json` | `{qid: {text, font?, size?, ink?}}` 或 `{qid: "文本"}` | AI 写，`fill_handwriting.mjs` 读 |
| `coding-answers.json` | `{qid: {lang, title, code}}` | AI 写，`run_code.mjs` 读 |
| `coding-results.json` | 运行结果 + 两张截图路径 | `run_code.mjs` 写，`fill_coding.mjs` 读 |

**超时兜底（防卡）**：测验 120 秒、视频弹题 20 秒内没有答案文件 → 自动选第一个选项继续，绝不卡住。用户不在场时也能跑完。

### 2.2 启动监控

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1   # 首次：生成 config.json
powershell -ExecutionPolicy Bypass -File scripts\start.ps1   # 启动 Edge + 监控
# 日志: <workdir>\watcher.log
```

watch.mjs 自带：断线自动重连、Edge 掉线自动重启（junction profile）、答题卡状态检测。

## 3. 关键 DOM 结构（选择器速查）

### 3.1 章节测验（iframe: `mooc-ans/work/doHomeWorkNew`）

```
入口按钮: 课程页 LI#dct2（"1视频 | 2测验"中的"2测验"），
         onclick=changeDisplayContent(2,2,chapterId,courseId,classId,'')
题目:   div.singleQuesId  (id="question<qid>")
选项:   li[onclick*="addChoice"], role=radio(单选)/checkbox(多选)；字母在 span[data]
判断题: span[data="true"/"false"]
提交:   .btnSubmit.workBtnIndex  (onclick="btnBlueSubmit()")
确认弹窗: 不是 #confirmSubWin！是 workPop() 动态创建:
         #workpop.maskDiv > .popDiv > #popcontent(提示文案) + #popok(文本"提交")
交卷后:  iframe URL 含 selectWorkQuestionYiPiYue（已批阅页）→ 调 window.app.nextUnit() 进入下一节
"下一节": 课程页文本为"下一节"的可见元素（最后一节时该按钮消失）
选中验证: document.getElementById('answer'+qid).value
```

### 3.2 视频弹题（iframe: `ananas/modules/video`）

```
弹窗:   div.tkTopic > .tkItem_title(题干) > ul.tkItem_ul > li.ans-videoquiz-opt
        > label > span.tkRadio > input[type=radio]   (判断: data="true"/"false")
提交:   #videoquiz-submit → 反馈 #spanHas(正确)/#spanNot(错误)/#spanNotBack(错误回看N分钟)
继续:   #videoquiz-continue
要点:   ① 点选项必须 radio.click()+checked+change 事件，仅 li.click() 常无效
        ② 答错会触发"回看"惩罚拖慢进度 → 尽量答对
```

### 3.3 考试（`exam/test/reVersionTestStartNew`，每页一题）

```
定位:   顶层 div.singleQuesId (data 属性 = qid)
单选:   div.answerBg.singleoption > span[data]  — 显示字母乱序!(randomOptions=true)
        正确答案映射看 data 属性，不是显示字母
多选:   span.addMultipleChoice（无容器 div，直接对 span 操作）
判断:   div.answerBg.judgeoption > span[data="true"/"false"]
翻页:   直接调 getTheNextQuestion(1)（上一题 -1），不要用 element.click()！
选中:   单选 → addChoice(选项div)；多选 → 手动加 class check_answer_dx + 写隐藏 input
隐藏值: document.getElementById('answer'+qid).value
        陷阱: input[name^="answer"] 会先匹配到 answerTimes，必须按 id 读！
交卷:   整卷预览 topreview() → 交卷 finalSubmit()
成绩:   结果页 body 文本含 "本次成绩X.X分"
重考:   jumpRetest() → 勾选 .face_agreement → startBtn(preEnterExam) → 确认弹窗 reTestActionCallBack()
```

### 3.4 作业（`mooc1.chaoxing.com/mooc2/work/...`）

```
列表页: mooc1.chaoxing.com/mooc2/work/list?courseId=&classId=&cpi=&t=&stuenc=&enc=
        条目: li[onclick*="goTask"] 的 data 属性 = 作答页 URL（含 workId/answerId/enc）
作答页: mooc-ans/mooc2/work/dowork?courseId=&classId=&workId=&answerId=&standardEnc=&enc=
题目:   div.questionLi；题型 input[name^=answertype]
        0单选 1多选 2填空 3判断 4简答 7计算
题干:   .mark_name 内文本；公式是 <img class="ans-latex-moudle" data="URL编码LaTeX">
选项:   div.answerBg[onclick="addChoice(this)"]，qid 属性=题目 qid
        字母<span class="num_option" data="A|B|C|D|true|false">
        ⚠️ 多选题的 num_option 没有 data → 用 aria-label 首字符定位
        ⚠️ 题图/公式全在 img[data] 里，decodeURIComponent 即可读，不用截图识图
答案值: document.getElementById('answer'+qid).value
        ⚠️ querySelectorAll('input[id^=answer]') 会先命中 answertype<qid>，必须按 id 精确读
保存:   a[onclick="saveWork()"] 文本"暂时保存"（不交卷，可再改）
提交:   a[onclick="submitValidate()"] 文本"提交"（有确认弹窗，且不可撤回）
计算/简答: textarea + UEditor(UE.getEditor(name))，脚本不自动填
```

### 3.5 计算题/简答题编辑器（UEditor）

```
容器:   每题一个 textarea[name=answer<qid>]，被 UEditor 接管为 ueditorInstant<N>
实例:   UE.instants 里的 N 个编辑器；用 container.closest('.questionLi').querySelector('textarea').name
        反查 qid（ueditorInstant<末尾> 可能是未初始化的模板实例，getContent 会抛错，要 try/catch）
上传:   实例 options.imageUrl = https://mooc1.chaoxing.com/upload-ans/ueditorupload/upload?t=..&enc2=..&uid=..&uploadtype=work
        POST multipart，字段名必须是 upfile，返回 {"state":"SUCCESS","url":"https://p.ananas.chaoxing.com/star3/origin/<hash>.png"}
        （字段 file/upload 会被拒："禁止上传的文件类型"）
插入:   ue.execCommand('insertimage', {src: url, width: w, height: h}); ue.sync();
校验:   textarea.value 里出现 <img src=...>；点"暂时保存"后刷新仍在
清除:   ue.setContent('') 再插入 = 覆盖原答案
```

## 4. 标准流程

### 4.1 刷课 + 弹题 + 章节测验（watch.mjs 全自动）

1. 确认 Edge 已带调试端口启动，课程页打开
2. 启动 watch.mjs，注入 shuake.js
3. 视频自动播放(1.5x)、自动切节；弹题/测验由监控处理
4. 测验出现 → 读 `quiz-questions.json` → AI 判断答案 → 写 `quiz-answers.json`
5. 观察 watcher.log 确认：选中验证通过 → 提交 → workpop 确认 → 已批阅 → 自动下一节

### 4.2 章节测验 —— 独立小脚本流程（推荐 / watch.mjs 卡住时使用）

**核心原则：每个脚本只做一件事、10 秒内退出。禁止把"点击+扫描+作答+提交"写进一个大脚本——
页面切换瞬间 `Runtime.evaluate` 会 pending 永不返回（表现为"卡住"）。**

逐节循环以下步骤（脚本位于 `scripts/quiz/`，全部 `node quiz/xxx.mjs` 调用）：

```
1. node quiz/click_quiz.mjs        # 点击 #dct2 进入测验
2. node quiz/scan_questions.mjs    # 扫描题目 → stdout + <workdir>/quiz-questions.json
3. （AI 步骤）分析题目 → 写 <workdir>/quiz-answers.json
     格式 {qid:"A"} 或 {qid:["A","B"]}；判断题 "true"/"false"
     ⚠️ 必须逐题分析（字体混淆见陷阱5），禁止默认选第一个！
4. node quiz/answer_quiz.mjs       # 读答案文件 → 点击选项 → 验证隐藏 input（消费后改名 .used-*）
5. node quiz/submit_quiz.mjs       # 点击"提交"，确认 #workpop 弹窗出现
6. node quiz/confirm_submit.mjs    # 点击 #popok"提交"确认
7. node quiz/next_chapter.mjs      # 点击"下一节" → 回到第 1 步
```

全部完成后验证：`node quiz/check_completion.mjs` → `completed` 数应等于章节总数、`hasNextChapter=false`。

实战要点：
- 每答完一节立即"提交→确认→下一节"，不要积压多节
- 若确认弹窗文案是"您还有未做完的 单选题，确认提交吗？"→ 说明有题未选中，
  **不要点它**，重扫题目补答后再提交（confirm_submit.mjs 会自动打印此警告）
- 上一节的"确认提交"弹窗有时会残留到下一节（DOM 里存在但可能不可见），
  先点确认再继续，否则后续扫描被遮挡
- 章节测验的选项直接 `li.click()` 即可（不要用考试页的 set_multi 那套手动 class 写法）

### 4.3 考试

1. 新标签打开考试 URL（`Target.createTarget`），不要动刷课页
2. 从考试说明页进入答题页：`node exam/enter_exam.mjs`
   - 自动"勾选我已阅读并同意 → 点击进入考试 → 处理确认弹窗（enterExamCallBack）"
   - **滑块验证（cx_comImageValidate/cx_rightBtn）CDP 模拟拖动实测无法稳定通过 → 需人工拖滑块**，
     完成后继续下一步
3. 逐题：`node exam/answer_exam.mjs <data字母>`（单选/判断）或 `node exam/set_multi.mjs A,B,C next`（多选）
   - 每个脚本自动"选中→下一题→打印当前题"；题目乱序出现，按题干判断
   - 每次调用只传一个答案；**无参数调用会误翻页，禁止**
4. 全部答完后：`topreview()` 整卷预览 → 检查答题数 → `finalSubmit()` 交卷
5. 结果页读"本次成绩" → 非满分 → `jumpRetest()` 重考 → 重复直到 100 分
   - 注意提示语可能变："取最高成绩"或"取最后一次成绩"

注意：exam/ 脚本的考试页定位已统一支持两种 URL：
`reVersionTestStartNew`（答题页）与 `exam-ans/exam/test` / `examcode`（说明页）。

### 4.4 作业（homework/ 独立小脚本）

**只做选择题/判断题时最稳；计算题、简答题留给人工（富文本编辑器）。**

```
1. 打开作业列表页（课程页"作业"标签的 iframe，跨域，直接访问其 src）：
   node homework/list_homework.mjs          # 打印名称/状态/作答页 URL，挑出目标 workId
2. 浏览器打开该作答页后：
   node homework/scan_homework.mjs          # 题目 → stdout + <workdir>/homework-questions.json
3. （AI 步骤）逐题作答，写 <workdir>/homework-answers.json
   {"<qid>": "C"}  单选/判断；{"<qid>": ["A","C","D"]} 多选；判断用 "true"/"false"
   ⚠️ qid 取每题 options[0].qid；公式看 stemTex / options[].tex（已是 LaTeX 源码）
4. node homework/answer_homework.mjs        # 点击并回读 #answer<qid> 校验（消费后改名 .used-*）
5. node homework/save_homework.mjs          # 暂时保存；要交卷用 --submit
6. node homework/check_homework.mjs         # 刷新页面复核：answered == total 才算保存成功
```

实战要点：
- **"暂时保存"不会改变列表页的"未交"状态**，但刷新作答页答案仍在 → 用 check_homework 验证，别看列表状态
- 只保存选择题、不碰计算题是安全的：暂时保存允许部分作答
- 提交（submitValidate）后无法改，务必先 check_homework 复核再交
- 多选答案在隐藏域里是拼接字符串（如 "ACD"），回读比数 class 更可靠

### 4.5 手写作答（handwriting/，计算题/简答题）

**用途：作业里的计算题、简答题要求手写时，把答案文本渲染成手写图片并上传到答题框。**

```powershell
# 1. 单独渲染一张手写图（调试/预览）
node scripts\handwriting\render_handwriting.mjs --text "解：..." --out hw.png --font 云烟体 --ink black

# 2. 批量填写：写 <workdir>\handwriting-answers.json 后执行
#    {"<qid>": {"text": "解：...", "font": "云烟体", "size": 32, "ink": "black"}, "<qid2>": "解：..."}
node scripts\handwriting\fill_handwriting.mjs              # 追加插入
node scripts\handwriting\fill_handwriting.mjs --replace    # 覆盖原内容
node scripts\handwriting\fill_handwriting.mjs --save       # 填完自动"暂时保存"
```

原理：`handright`（该项目同款渲染库）把文本按手写体逐字摆放，带随机倾斜/字距扰动，
输出 PNG；随后在页面内用 UEditor 的 `imageUrl` 上传得到 CDN 链接，再 `insertimage` 插入。

要点：
- qid 取 `scan_homework.mjs` 里该题的 `options[0].qid`（计算题没有选项时取 `textarea.name.replace('answer','')`）
- 手写字体缺字形（∇、∑ 等）会被 `render_handwriting.py` 里的 NORMALIZE 映射成 ASCII，尽量写成 `grad`、`sum` 这类文本
- 长答案会自动分页（多张图依次插入）；建议单题控制在 300 字内，避免图片过高
- 数学式建议写成 `x1^2 + 2x1x2`、`H^-1` 这类纯文本形式，比排版公式更接近手写答题

### 4.6 手写工作台（可视化调参，任何用户可用）

生成手写图之前想挑字体、调手感时，起一个本地网页界面：

```powershell
node scripts\handwriting\studio.mjs            # 默认 http://127.0.0.1:8765/ ，端口占用会自动 +1
node scripts\handwriting\studio.mjs --no-open  # 不自动开浏览器
```

界面能力：
- 字体下拉：云烟体 / 华阳手写体 / 李国夫手写体 / 神韵英子楷书 / 青叶手写体（首次选中会自动下载）
- 滑块：字号 20-60、行距、字间距、潦草度（倾斜扰动 0-0.30）、画布宽度；墨色：黑 / 蓝 / 深蓝
- 右侧实时预览就是 **handright 的真实渲染结果**（不是浏览器字体近似）
- "保存为默认配置" → 写入 `<workdir>/handwriting-profile.json`

之后 `fill_handwriting.mjs` 自动套用该配置（单题仍可在 `handwriting-answers.json` 里用
`font/size/ink/lineSpacing/theta` 覆盖），无需每次传参。

> 工作台只监听 127.0.0.1，不上传任何内容到外部；预览图落在 `<workdir>/handwriting/_preview.png`。

### 4.7 编程题（coding/：写码 → 运行 → 截图 → 贴图）

**适用：题目要求"编程实现""附程序和结果"（如最速下降法/牛顿法的 Matlab 程序）。**

```powershell
node scripts\coding\detect_coding.mjs    # 识别候选题（题型 4/7 + 编程关键词），写 coding-questions.json
# （AI 步骤）按题目写代码，写 <workdir>\coding-answers.json：
#   {"406052332": {"lang":"python","title":"steepest_newton.py","code":"import numpy as np\n..."}}
node scripts\coding\run_code.mjs          # 执行 + 生成 <qid>-code.png（编辑器风）和 <qid>-out.png（终端风）
node scripts\coding\fill_coding.mjs --replace --save
```

- 支持 `python` / `node` / `bash`；**Matlab 不支持**，让 AI 改写成 Python（numpy 即可）
- 运行超时 90s，stderr 会并入输出截图；`exit != 0` 时先看 `coding-results.json` 再贴图
- 代码截图带行号与语法高亮；输出截图含 `$ python3 xxx.py` 提示行
- 中文输出会自动切中文字体（否则是方块）；这要求本机有中文字体（Windows 自带 msyh/simsun）

## 5. 已知陷阱

1. **addChoice 是 toggle**：同一选项点两次会取消选中；写脚本必须检查 `check_answer` 类
2. **quiz-answers.json 被旧进程消费**：重启 watcher 后必须重新写答案文件
3. **模板字符串注入**：往页面 JS 里插 JSON 时，模板里写 `const x = __TOKEN__;` 再用 `.replace('__TOKEN__', JSON.stringify(data))`，**不要**在模板里用 `${}` 拼字面量
4. **页面切换瞬间** evaluate 会失败（context destroyed），脚本要重试/等待
5. **题库字体混淆** (font-cxsecret)：章节测验 DOM 文本是乱码字形，需按上下文还原（如"坖=电"）；考试页文本正常
6. **多选题 addMultipleChoice(span) 无效**：该函数用 `$(obj).find('.addMultipleChoice')` 找子元素，传 span 本身找不到 → 必须手动加 class + 写隐藏 input（见 set_multi.mjs）
7. 交卷后弹出的"作答时间耗尽"等对话框是隐藏模板，**扫描可见弹窗时不要只按 getClientRects 判断**，要同时检查 display/visibility
8. **大脚本必卡**：把多步流程（点击→扫描→作答→提交→下一节）合写进一个长驻脚本时，页面切换会让 `Runtime.evaluate` 永久 pending（实测多次卡死）。此场景一律拆分为 `quiz/` 那样的独立小脚本，每个只调用 1-2 次 evaluate 后退出
9. **章节测验禁止默认作答**：字体混淆只影响显示层，选项 data 属性可靠；但题干/选项必须按上下文还原后**逐题分析**（曾有"默认全选第一个"导致正确率无保证的教训）。仔细读题并逐条核对选项后再写 quiz-answers.json
10. **残留弹窗遮挡**：上一节提交完成的 #workpop 弹窗 DOM 可能残留到下一节。进入新节先检查 #workpop 是否可见，是则先点 #popok/#取消清掉，再点击测验
11. **滑块验证无法自动过**：考试进入时可能弹点选/拖动滑块（`.cx_comImageValidate` + `.cx_rightBtn` + canvas）。
    实测 Input.dispatchMouseEvent 模拟拖动不能稳定通过（页面轨迹校验），且大脚本会卡死 →
    直接让用户人工拖滑块，完成后再继续跑脚本。**不要在此浪费时间反复试**
12. **作业选项是公式图片时不要截图识图**：`img.ans-latex-moudle` 的 `data` 属性是 URL 编码的 LaTeX 源码，
    `decodeURIComponent` 后可直接读题；截图反而会被容器裁切、失去精度
13. **作业多选题选项没有 data 属性**：`span.num_option` 的 data 为空，需用 `aria-label` 首字符（"A …"/"B …"）定位；
    回读用 `#answer<qid>.value`（多选为 "ACD" 形式拼接）
14. **`id^=answer` 会误命中 `answertype<qid>`**：题型隐藏域 id 也是 answer 开头，取值必须 `getElementById('answer'+qid)`
15. **手写图片上传字段必须是 `upfile`**：UEditor 的 imageUrl 接口只认这个字段名，`file`/`upload` 返回"禁止上传的文件类型"
16. **`UE.instants` 里有未初始化实例**：对它调 `getContent()` 会抛 `Cannot read properties of undefined`，
    遍历时必须 try/catch，并靠 `container.closest('.questionLi')` 反查 qid 来确定真正的编辑器
17. **UEditor 内容要 `sync()` 才进 textarea**：执行 `insertimage` 后必须调 `ue.sync()`，
    否则 `textarea.value` 为空，"暂时保存"会丢图
18. **考务确认弹窗的连锁调用**：进入考试的确认弹窗按钮应直接调页面函数 `enterExamCallBack()`
    （`#tabIntoexam2` 的 onclick），不要模拟点击坐标；勾选同意点是 `.face_agreement`（不是 checkbox）

## 6. 参考资料

- 考试结构样例：90题 = 45单选(1分) + 15多选(2分) + 30判断(1分)，60分钟，随机题序
- 章节测验实测样例：某实验室安全课 23 节，每节 1 个测验约 3 题（单选/多选/判断混合）；
  入口 `#dct2`，测验页 iframe=`doHomeWorkNew`，交卷后自动进入已批阅页
- 代码注入统一走 `Runtime.evaluate`（returnByValue: true），脚本文件统一用 `.mjs`
- quiz/ 脚本全部支持无 config.json 运行的默认值；config.json 查找顺序：
  同目录 → 上级 → 上上级（兼容 scripts/quiz/ 两级嵌套）

## 7. 雨课堂（yuketang.cn）刷课 + 作业

脚本在 `scripts/yuketang/`（CDP 复用 9222 端口的 Edge，需已登录 yuketang.cn）。
环境变量 `YKT_WORKDIR` 指定工作目录（默认 `~/桌面/code/_xxt_work/ykt`），产物：
`catalog.json`、`video-results.json`、`homework/<leafId>-{raw,questions}.json`、`answers/<leafId>.json`。

```
node catalog.mjs                        # 拉课程目录+进度 → catalog.json（视频/作业/讨论清单）
node video.mjs <leafId>                 # 刷单集视频
node video.mjs --all                    # 刷全部未完成视频（心跳法，几十秒一集）
node homework_scan.mjs <leafId>         # 抓作业题 + 下载加密字体 → 解密成可读 JSON
node homework_do2.mjs <leafId>          # 逐题作答并提交（页面上操作；有防作弊风险，见下）
```

关键接口（页面内 fetch，需带 `X-CSRFToken` + `xtbz: ykt` + `uv-id` + `classroom-id` 头）：

- 目录/进度：`GET /c27/online_courseware/schedule/course/progress/?classroom_id=<cid>`
  → 55 个学习单元，`leaf_type` 0=视频 / 6=作业 / 4=讨论 / 7=文章，`progress` 即完成率
- 章节树（含 node_id）：`GET /mooc-api/v1/lms/learn/course/chapter?cid=<cid>&sign=<sign>&classroom_id=<cid>`
- 视频进度：`GET /video-log/get_video_watch_progress/?cid=<course_id>&user_id=..&classroom_id=..&video_type=video&vtype=rate&video_id=..`
- 视频心跳：`POST /video-log/heartbeat/`，body `{heart_data:[{i:5,cp,ts,v,c,cc,skuid,classroomid,...}]}`。
  ⚠️ 2026-11 实测：新版雨课堂会**回滚**心跳伪造的进度（会话结束后目录进度被重置），
  且对改 `playbackRate` 的播放也做服务端校验。可靠做法只有**正常速度真实播放**；`play_video.mjs` 保留仅作参考。
  `cc` 取 `leaf_info.content_info.media.ccid`；`c` 是课程 id（752959），不是 classroomId。
- 作业题：`GET /mooc-api/v1/lms/exercise/get_exercise_list/<leaf_type_id>/<sku_id>/`
  - 题干/选项被 `exam_font_<hash>.ttf` 混淆：该字体是思源黑体子集，用「字形轮廓 hash → 真字符」映射
    （`mapping_file.json`，来自 MuWinds/yuketangHelperBUU）+ NFKC + 部首修正即可还原；
  - 字体 URL 在页面 CSS `@font-face` 的 `font-family: exam-data-decrypt-font` 里；
  - 作业页是 iframe：`/v2/web/iframe-exercise/<classroomId>/<leafId>?noLeftMenu=1`
- 主观题：UEditor（`window.UE.instants`，`setContent + sync`）


### 作业作答（实测可用）

- **提交接口**：`POST /mooc-api/v1/lms/exercise/problem_apply/?term=latest&uv_id=2685`
  body：`{"classroom_id":31932696,"problem_id":<pid>,"answer":["C"]}` —— **answer 必须是数组**
  - 单选 `["B"]`、多选 `["A","B","D"]`、判断 `["true"]`/`["false"]`（选项 key 就是 true/false）、
    简答/主观 `["整段文本"]`（返回 `my_score:-1` 表示待人工批改，但已入库）
  - 响应里 `data.my_score` 可直接判断对错（客观题），`data.my_count/count` 是已用次数/可答次数
- 题目 id 列表：`GET /mooc-api/v1/lms/exercise/get_exercise_list/<leaf_type_id>/<sku_id>/`
  → `data.problems[].problem_id / index / content.Type / user.my_count / user.count`
- 限速：连续提交太快会返回 `{"detail":"请求超过了限速。 Expected available in N seconds."}`，
  等待 N+1 秒重试即可（脚本已处理）
- **作业未发布**：`get_exercise_list` 返回 `msg:"作业不在发布时间内"` 且 problems 为空，
  页面表现为一直"正在加载，请稍后…"——这种作业无法作答，跳过即可
- 页面作答的坑（若走 UI 而不是 API）：
  - 「下一题」按钮被一个透明 `LI` 覆盖，坐标点击/JS 点 `button` 才能前进；
  - 「提交」才会保存本题并自动跳到下一题（刚提交完按钮变「已提交」且禁用）；
  - 提交后可能弹出安全核验（拖动起→1→2→3→终），不完成会拦截后续操作；
  - 页面有防作弊 SDK（`cdp-debug`/`pointer`/`event-trust` 等风控分组），CDP 合成点击会被计分，
    风险分 ≥20 会弹挑战，建议优先用 API 提交（`homework_api.mjs`）

- 脚本：`homework_api.mjs`（读取 `homework/<leafId>-questions.json` + `answers/<leafId>.json` 逐题提交，支持 `--all`/`--dry`）

### ⚠️ 作业防作弊（重要）

雨课堂新版作业启用了防作弊 SDK：`GET /c27/anti-cheat/config?scene=homework&assignmentId=..`，
其中 challenge 规则含 `environment.webdriver.hit`（检测自动化）、`submission.success-without-ui.multiple`（检测无 UI 提交）、
`decoy.distinct-types.multiple`（**诱饵题**：接口可能返回假题面/假字体），风控分达阈值（默认 20）会弹挑战，
表现之一是页面「下一题/提交」点击无效、导航被锁，证据经 `POST /c27/anti-cheat/evidence/` 上报。

结论：**脚本适合用来"解题"（抓题+解密+生成答案），不建议直接自动提交**；
人工在页面上点选答案即可。视频也建议正常播放（可用 2 倍速），伪造进度会被回滚。

- 依赖：python3 + `fontTools` + `beautifulsoup4`
- 参考项目：Niuwh/yuketang-jiaoben（油猴脚本，DOM 流程）、MuWinds/yuketangHelperBUU（API + 字体解密 + 作业提交）
