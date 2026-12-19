# final-exam-review-kit · 期末复习 Claude Skill

> **English** · A Claude Agent Skill for final-exam review. Give Claude your course slides, textbook, the teacher's key points and homework answers; it builds an **expandable multi-level mind map**, a **self-graded quiz bank with a wrong-answer book**, **step-by-step worked solutions with fill-in answer templates**, and **printable PDFs that never split table rows across pages**. Hard rules stop the usual AI failure modes: silently dropping "unimportant" topics, inventing practice problems, and arithmetic slips (all calculations are generated and verified by code in `tools/`, with regression tests against textbook exercises). Works for any major and any course, and with other AI assistants (ChatGPT, Gemini, etc.) by pasting `skill/SKILL.md` as a prompt; the worked examples come from *Principles of Communications* (Fan Changxin, 7th ed.).

<p align="center">
  <img src="docs/demo_pcm.png" width="49%" alt="A-law PCM step-by-step encoding">
  <img src="docs/demo_code.png" width="49%" alt="Syndrome decoding and cyclic-code encoding">
</p>
<p align="center"><sub>tools/ 自动生成的卷面步骤：左为 A 律 PCM 逐次比较编码，右为校正子纠错与循环码编码竖式</sub></p>

一个给 Claude 用的期末复习技能（Agent Skill）。把一门课的 PPT、电子版教材、老师划的重点、作业题和答案交给 Claude，它会按固定的规则生成一套复习材料：

- **可层层展开的思维导图**：课程 → 章 → 节 → 知识点 → 细分点。点到底层，能看到大白话解释、公式及每个符号的含义、老师原话和出处、对应题目、易错点、跨章节联系。
- **互动题库**：选择题点选后即时判分；填空题输入作答、自动核对。错题自动进入错题本，可以只刷错题。
- **计算大题精讲**：先把每章大题对应到作业里的全部题目，再逐题写卷面步骤和大白话解释，最后总结套路，给出填空式答题模板。
- **可打印 PDF**：彩色、带页码，表格和文字不会被分页截断。

## 为什么做这个

我在用 AI 准备《通信原理》期末考试时，反复遇到这几类问题：

| 遇到的问题 | 技能里写死的规则 |
|---|---|
| AI 觉得“不重要”就自己删掉知识点 | 以老师重点为纲、资料全覆盖；只有老师明确说“不考”才能标注，而且不删，灰色保留 |
| 总结成“缩略本”，公式符号不解释 | 不准缩略；每个公式的每个符号都要解释 |
| 例题是自己编的，和考试对不上 | 优先用作业题、往年题；自己出的题必须标“改编” |
| 大题只给结论，不会照着写 | 逐题写卷面步骤，套路的每一步都标明对应哪道作业题，并给填空模板 |
| 照抄作业答案里的笔误 | 计算用代码验算，发现笔误要指出并改正 |
| PDF 分页把表格行切断 | 用 Chrome 渲染，加防分页设置，逐页检查 |
| 做完不知道有没有漏 | 先列资料清单，交付时附覆盖核对表 |

## 怎么用

1. 在 Claude（claude.ai）里添加这个技能：上传 `skill/SKILL.md`，或把 `skill` 文件夹打包成 zip 后上传。
2. 新开一个对话，上传课程资料，说“帮我做【课程名】的期末复习”。
3. Claude 会先列出资料清单，把不清楚的地方一次问完；你确认大纲后，它再一章一章生成。

### 用其他 AI（ChatGPT、Gemini、豆包、Kimi 等）

`skill/SKILL.md` 本质上是一份规则说明，任何 AI 都能用：

1. 打开 `skill/SKILL.md`，复制 `---` 之后的全部正文；
2. 在 ChatGPT（自定义指令或项目说明）、Gemini（Gem）、豆包、Kimi 等对话开头粘贴，或者设成长期指令；
3. 上传课程资料，说“按上面的规则帮我做 XX 课的期末复习”。

区别只在于 Claude 能自动调用这个技能，其他 AI 需要手动粘贴。互动网页要求那个 AI 能生成网页（如 ChatGPT、Gemini 的 Canvas）；`tools/` 里的 Python 工具和用哪个 AI 无关。

适用于任何专业、任何课程，本仓库的示例来自《通信原理》。

## 配套工具（tools/）

为了让讲义里的计算步骤可靠，计算部分不靠 AI 心算，而是用代码生成并验算：

| 文件 | 作用 |
|---|---|
| `tools/gf2_code.py` | 线性分组码／循环码：行变换化典型（输出每一步 r+r→r）、G↔H 转换、列全部码组、最小码距与检纠错能力、校正子逐行计算与纠错、循环码生成矩阵、模 2 长除法竖式、由码组循环移位求 g(x) |
| `tools/pcm_alaw.py` | A 律 13 折线 PCM 逐次比较编码：电压换算成 Δ、7 次比较逐行输出（含“相等按大于”）、编码电平、量化误差、11 位线性码、译码电平与 12 位码 |
| `tools/pdf_render.py` | HTML→PDF：Chrome 无头打印＋防分页 CSS，表格行和方框不跨页截断，自动加页码 |
| `tests/test_cases.py` | 用教材课后习题和补充习题的已知结果做回归测试（只记录参数和结果，不含题目原文） |

```bash
python tools/pcm_alaw.py        # 示例：+635Δ 的完整编码步骤
python tools/gf2_code.py        # 示例：校正子纠错、循环码编码竖式
python -m pytest tests          # 8 项测试全部通过
python tools/pdf_render.py in.html out.pdf
```

## 实际使用

在《通信原理》（樊昌信 第 7 版）期末复习中用这套技能和工具生成了 10 余份讲义，共 100 多页，覆盖 5 类计算大题（模拟调制抗噪声、无码间串扰、二进制数字调制误码率、PCM 编码、线性分组码／循环码）以及全部章节的选择填空题。计算结果与作业答案逐一核对，过程中发现并标注了参考答案中的几处笔误。

## 文件

```
skill/SKILL.md        技能本体（规则和流程）
tools/gf2_code.py     线性分组码 / 循环码工具
tools/pcm_alaw.py     A 律 13 折线 PCM 编译码
tools/pdf_render.py   防截断 PDF 渲染
tests/test_cases.py   回归测试
examples/make_demo.py 生成 README 演示图
```

## 说明

- 本仓库只包含技能说明，不包含任何课程资料。教材、PPT、习题答案的版权归原作者，请勿上传到公开仓库。
- 生成内容的准确性以教材和老师要求为准，使用时请自行核对。

## License

MIT
