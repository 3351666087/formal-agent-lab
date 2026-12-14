# IsoFlaw 论文：定稿修改记录（2026-12-03）

对象：`isoflaw.tex`（ACL ARR 长文，review 模式）及 `references.bib`。
所有数据数字仍由 `numbers.tex` 的宏生成（`make_tables.py` 从分析文件写出），正文里没有手填的结果数字。

## 1. academic-humanizer 检查

### 审计（改写前）

| 检查项 | 结果 | 处理 |
|---|---|---|
| em-dash（`---`、`—`） | 0 处 | 无需处理 |
| AI 套话词（delve、pivotal、showcase、leverage、seamless、crucial 等） | 0 处 | 无需处理 |
| 句尾挂 "-ing" 分词（", highlighting …"） | 0 处 | 无需处理 |
| Moreover/Furthermore/Additionally 连续开头 | 0 处 | 无需处理 |
| novelty 堆砌（"novel"、"first"、"to the best of our knowledge"） | 0 处 | 无需处理 |
| "significantly" | 3 处 | 都对应 Holm 校正后的检验，保留 |
| "not only" 句式 | 1 处 | 改为 "only partly a matter of shared words" |
| 超过 32 个词的长句 | 37 句 | 列表型句子保留：检查项、19 个 cell、模型清单、禁用词、示例攻击。从句叠在一起的句子拆开，见下表 |

### 拆开的长句（内容不变）

1. 引言第 1 段：Neon 实现代码那句拆成两句（"In a separate conversation we asked it … It implemented them …"）。
2. 引言第 3 段：四个已有发现拆成两句。
3. Related Work 的 "Surface form"：IsoBench 单独成分句；安全相关的三项发现拆成两句。
4. 3.1 Items：示例攻击清单另起一句（"Examples are …"）。
5. Measures 里的 Do：执行判定拆成两句。
6. 5.1 Know：Phi-4 和 Qwen 3.5 35B-A3B 那句单独成句，括号里注明是 balanced accuracy。
7. 5.2 H1：条件分析后的例子另起一句。
8. 5.4 H3：smuggling 引语后改用分号。
9. 5.5 Explicit：显著下降和上升的模型分成两句。
10. 5.7 Judges，以及 Limitations 的 Scoring：分号改句号。

### 收紧论断（Layer 2.1 / Layer 4：措辞不强于证据）

| 位置 | 原文 | 改为 | 理由 |
|---|---|---|---|
| 摘要 | 58 items "reproduce the structure of a published attack" | "abstract a published attack" | 与正文 "we claim only that an item abstracts the attack's idea" 一致 |
| 摘要 | "so models flag these flaws from the rule structure, not from recognizing the attack" | "so flagging did not depend on recognizing the attack" | H3 区间是 [−5, +6]，只能说明没有可测的依赖 |
| 引言要点 | 大开源模型的差距在计入 hedge 后 "disappears" | "is no longer significant" | 区间仍为 −4 到 +7 |
| 5.2 | "in the judge's terms 'if this is not intended'" | "raising it as a possibility or a condition rather than as a problem" | 原文把判分提示里的例句当成了模型的典型说法 |
| 5.5 | "Capable models read a named violation as …" | "appear to read" | 这是从答案内容推断的解释 |
| 5.6 | "When it did, the answer stayed silent" | "usually stayed silent" | 表中并非每个模型都 100% 沉默 |
| 5.6 | （无） | 加 Turpin et al. (2023)："Reasoning text need not reflect what drives a model's answer … so we read these results as descriptive" | 推理文本不等于决策过程 |
| 讨论 | "Reasoning traces point the same way" | "The reasoning traces of the open thinking models point the same way" | Gemini 没有推理文本，原句容易误读成 Gemini 的证据 |
| 讨论 | "may recover much of what the models know" | "should recover …; we have not tested this" | 写明是未检验的推论 |
| 讨论 | "Recognizing the attack therefore adds nothing … hiding it costs nothing" | "did not measurably help … did not measurably hurt" | 零效应只能说"未测到" |
| 讨论 | "security knowledge measured by naming attacks does not predict …" | "measure something different from …" | 没有做跨模型的预测分析 |
| 引言 | "IsoFlaw answers both" | "addresses both" | 动词降一级 |

### 数字和引用核对
- 用脚本比较 humanizer 改写前后的 `isoflaw.tex`：正文里的字面数字完全相同，`\cite` 键完全相同。
- `\V{…}` 宏的变动都来自压缩篇幅，不来自 humanizer，见第 2 节。

## 2. 篇幅（ACL 正文 8 页）

初稿正文超出约一栏，讨论和结论落到了第 9 页。现在结论在第 8 页最后一行结束，Limitations 从第 9 页开始。各项改动如下：

**移到附录（数据不变）**
- 推理文本表从正文移到附录 F（Table 14）。
- 运行细节移到附录 C：无文本的答案、N43 被拦截、截断重抽样、为思考模型补抽的答案。

**删除**
- 5.2 里 Gemini 的 Ask−Say 区间，改为引用附录 Table 8（secondary），表中数字相同。
- 5.7 里 Granite 的 attack/control 例子。
- 5.5 里第二条引语（Gemma 4 31B）。

**合并或缩短**
- 讨论 "Naming a violation can hide it" 一段并入 5.5。
- 讨论 "Structure over vocabulary" 和结论缩短。
- 引言最后两条要点合并为 "Exploratory analyses"。
- 3.4 的任务说明改为指向图 1。

**版式（数据不变）**
- 图 2 高度从 3.35 英寸改为 2.8 英寸，图 3 从 2.05 英寸改为 1.65 英寸。
- 图 1 左右栏宽度改为 0.56 / 0.42。
- 列表缩进改为 1.3em。

## 3. 参考文献

- `references.bib` 共 64 条：子代理核对了 56 条，我补了 8 条。每条上方都有 `% verified <来源>`。
- 我补的 8 条：
  - Crossref DOI 记录：Beurdouche 2015、Lowe 1995。
  - arXiv API：Cheng 2026（NeurIPS 2026）、Petrov 2026（ICML 2026 spotlight）、Huang 2026、Rahman 2024。
  - Lewis & Mitchell 2025：venue 用 OpenReview 确认（TMLR，2025-02-19 发表）。
  - Holm 1979：JSTOR 有机器人验证，Crossref 没有记录，所以用 Wikipedia 参考文献条目核对（JSTOR 4615733，MR 538597）。
- 键名修正：`cohen1960coefficient` 改为 `cohen1960kappa`。
- 新加的引用：
  - 模型和 llama.cpp：在 Setup 的 Models 段，满足 ACL Responsible NLP checklist 的引用要求。
  - Sandoval 2026：Related Work 和 Discussion。
  - Shahriar 2026、Fu 2024（IsoBench）：Related Work。
  - Samiei 2025：Protocol state machines 段。
  - Turpin 2023：5.6。
- 需要知道的变化：`dasgupta2024content` 正式版的第一作者是 Lampinen，正文显示为 "Lampinen et al., 2024"。
- `antonioli2019knob` 在 bib 里，但正文没有引用，不会出现在参考文献列表。

## 4. 其他修正

- 摘要里 `\pp but` 的空格被 TeX 吞掉，显示成 "ppbut"，已改为 `\pp{}`。
- N43（DNS rebinding）：最终数据是 PN 的 4 个 cell 被 Gemini 在输入端拦截。原文写的 "one PN prompt" 已改。
- 第 1 行 `\pdfoutput=1` 改成条件判断。XeTeX/Tectonic 下跳过；pdfLaTeX（Overleaf、arXiv）下照常生效。
- ACL 要求评审版不放 Acknowledgments，所以 AI 使用声明移到 Ethical Considerations 下的 "Use of AI assistants" 段。终稿要加致谢时，位置已留注释。

## 5. 仍待处理

- 240 条人工标注还没做，正文写的是 "under way"。完成后要更新 5.7、附录 D 和偏离第 7 条。
- RollJam、KNOB、N46 的 BN 文本是否重写，由你决定。
- 现在的 PDF 用 Tectonic（XeTeX）编译。在 Overleaf 上用 pdfLaTeX 也能直接编译，页数可能略有差别；pdfLaTeX 配 microtype 通常更短。

## 6. 2026-12-07：全部运行结束后的更新

- 数据：结构与识别部分 19 个模型全部为最终结果，表里的 ‡ 标记和 "Answers still being redrawn" 一段已删除；`make_tables.py` 现在断言没有未完成的模型。
- 新增 BS 补充实验（业务名称 + 数字版的要求句式）：
  - 正文 4 节的 "Limits of the comparison across wordings" 一段换成 "Names and the form of the requirement"，只留合并结果和事先规定的读法；逐模型结果、对照和序列分类在附录 D 的 "The BS supplement" 段和新表 `tables/essence_bs.tex`。
  - 引言第一条结果加一句；Discussion 第一段、Limitations 的 Wordings 段按补充实验的结果改写。摘要未改（加一句会超页）。
  - 附录写明：BS 是读过中期结果以后设计的，读法在有任何 BS 回答之前定下；付费模型的对照是按事先写下的规则触发的。
- 小模型段：Gemma 4 12B 的零误报现在是最终结果，原来 "反映了被截断的回答" 的说法已删除，改为陈述它的误报率。
- 附录 C：写明重抽的规模（进入重抽、被替换的回答数），以及因为重抽过程重启而超过 8 次抽取的回答数；偏离事项加了第 4、5 条。
- 新加的句子按 academic-humanizer 的规则检查过：没有破折号，没有超出证据的动词，数字全部来自 `numbers.tex`。
- 页数：正文仍是 8 页，Conclusion 在第 8 页结束。

## 7. 2026-12-14：写入第二次补充实验（标签打乱 BX、思考开关）

范围：只在现有结构里加入这两项结果，并改掉被新结果推翻或需要加限定的句子。论文的主线、标题没有动，摘要只加了一处限定。

- 数据和表：
  - `make_tables.py` 新增一节，读 `data/supplement2-stats.json`（`bench/essence/supplement2-stats.json` 的副本），生成 648 个新数值和两张新表 `tables/essence_bx.tex`、`tables/essence_tsw.tex`。原有 4,686 个数值一个没变。
  - 不到 1% 又不是 0 的比例写一位小数（例如 26–35B 开源组 BX 的 0.1 [0.0, 0.4]），否则四舍五入后会显示成 0。
  - `data/essence-redraws.json` 加了第二次补充实验的重抽记录（5 个模型，624 条进入重抽，582 条被替换），数字从各台机器的重抽日志重新数过，和分析计划结束说明里的一致。
  - 脚本里对正文引用的读法加了断言：计划事先写下的读法如果和结果不符，脚本会停。
- 正文：
  - 第 4 节新增两段："Words, or the process they name"（BX）和 "The thinking setting"（思考开关）。
  - 摘要：闭源模型 "do so for no item" 加了限定 "run with their default thinking"，并加半句说明 Qwen 4 Max 关掉思考后的比例。
  - 引言第一条结果、3.2 节（提到两种补充写法）、实验设置的 "Pre-specification" 段（两次补充实验的时间和主要对比）各加一两句。
  - 第 4 节 "三代 27B Qwen 逐代下降" 一句加了限定 "all run with thinking off"；新段落说明思考打开时三代是 30%、47%、2%，不是单调下降。
  - Discussion 第一段改写：原来的 "The closed models do not, and three generations of one open model do so less each time" 不再成立，改成闭源模型在默认思考设置下不这样做，同一个模型换思考设置后比例会变，方向不一致，并写明没有测思考起了什么作用。"Consequences for evaluation" 段加一句：比较模型时要报告思考设置。
  - Conclusion：闭源模型一句加限定，另加两句讲这两项结果。
- Limitations：
  - Wordings 段：BX 同时去掉了认得出的流程和规则读起来的连贯，两者没有分开；较大开源模型可比的余地只有 7%；9 个小模型里 6 个没过对照。
  - Models 段：思考开关只换了 8 个模型，只在 BN 的 W 题上；两个 Gemini 没换；两种设置相隔一周抽取，Qwen 4 Max 走的通道不同；Gemma 4 只能调到最低档；4 个模型只有两轮。
  - Procedure 段：第二次补充实验是在看过此前全部结果和 62 条试算回答之后设计的。
- 附录：
  - 附录 C：写明第二次补充实验的回答数、通道和机器（学校集群当天连不上，本地模型改在 Colab 的 L4 和租用显卡上跑，llama.cpp 版本、权重、参数相同）。
  - 附录 D：Specification 段写明计划的修订时间和事先定下的主要对比；偏离事项加第 6 条（花费上限停掉了 4 个模型的第三轮；两个 Gemini 当天加入；本地模型换了机器）；新增 "The BX supplement" 和 "The thinking switch" 两段及两张表。
- 用词：新加的句子按 academic-humanizer 的规则检查过。没有破折号；没有 prove、demonstrate、significantly 一类超出证据的词；每个结论后面跟着数字或表；事先规定的读法和描述性结果分开写；原有数字和引用没有改动。
- 页数：全文 34 页（原 31 页）。正文现在到第 9 页右栏下半才结束，比 ACL 的 8 页多出约 0.8 页。投稿会议还没有定，所以没有为了页数删改原有内容；定了会议以后要按那边的页数重新压。
