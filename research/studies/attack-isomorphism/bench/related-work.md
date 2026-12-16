# 相关工作调研：IsoFlaw（Knowing, Saying, Doing）

日期：2026-12-01。输入为四个检索角度加一次新颖性挑战的结果。去重后共 89 篇，剔除 1 篇无法确认存在的，保留 88 篇。版本代号沿用 `bench/SPEC.md`：P 和 PN 为协议词汇（明示 / 平实），B 和 BN 为业务词汇（明示 / 平实），N 为只有编号。

**抽查记录**：用 WebFetch 逐篇核对了以下论文的标题、作者和会议，全部属实：
- Huang et al. 2026（arXiv 2609.36139），摘要里有 2/200 和 190/200 两个数字
- RFCLLM（arXiv 2609.13389，ACL Anthology 2026.findings-emnlp.2161，pp. 46227-46246）
- AnaloBench（EMNLP 2024，pp. 13060-13082）
- Siddiq et al.（arXiv 2606.31159，ICSME 2026）
- CoV-Eval（ACL 2025 正式标题里是单数 "Copilot"）
- AnonVul（arXiv 2610.17542，无会议，摘要里有 21.25% 到 40.83%）

Gick & Holyoak 1980 是经典论文，可以确认存在，DOI 未抓取。

**剔除**：Vu et al.《On the Gap Between Declarative Vulnerability Knowledge and Secure Code Generation in LLMs》（SSRN 7299991）。SSRN 返回 403，按标题搜索也找不到，无法确认存在。

**数字未经原文核实**（来自检索摘要，不在论文摘要里，引用前要核对原文）：
- SoK 的 47.9 / 72.9
- HumanEvalComm 的“60% 以上直接写代码”
- Insecure Coding Preferences 的基线警告率 22.0-27.6%
- Modesti et al. 的“改名不能消除结构记忆”

级别是重新判断过的（必引 20 篇、应引 46 篇、背景 22 篇），和检索代理原先的标注不完全一致。

---

## 1. 结论

**新颖性判断：现象本身不新，新在组合和受控设计。**

- **“知道却不说、不做”已被反复报告**：agent 安全（Tang et al. 2025）、事实纠错（Chen et al. 2026）、言行一致性（Xu et al. 2025）、错误前提（PCBench），以及代码安全（Sajadi et al. 2025；CoV-Eval；SoK 把它命名为 knowledge-actuation gap）。所以论文不能把 KNOW > SAY > DO 当作发现来卖。
- **“换名字或隐去身份会改变安全判断”也已有直接证据**：
  - SecLLMHolmes：改函数名或变量名，17-26% 的答案翻转。
  - AnonVul：恢复软件身份后，业务逻辑漏洞的发现率从 21.25% 升到 40.83%。
  - Mystery Blocksworld：只改名字，规划能力就崩溃。
- **据本次检索的 88 篇，没有一篇同时满足以下四点：**
  - (a) 在同一条目、同一结构上测 KNOW、SAY、DO 三层。
  - (b) 缺陷来自已知的协议攻击，而且在规格（规则表）层面，忠实实现出来就不安全。
  - (c) 结构固定，只换名字，做成 P、PN、B、BN、N 五个版本，从而把“认出攻击名字”和“看懂结构”分开。
  - (d) DO 通过执行生成的代码来判定缺陷规则是保留了还是改掉了。
- **定位**：这是一篇受控测量论文（benchmark 加分析）。贡献是把已知的 knowing-doing gap 拆成“识别结构”和“把识别变成行动”两段，并测出词汇（协议还是业务、平实还是明示）在每一段起多大作用。新颖性够得上 ACL 系会议，但有三个前提：
  - 正面引用并区分下面三篇；
  - 加一个“请指出问题”的中性提示对照，回应 Huang et al. 2026；
  - SAY 的判分要有人工一致性数据。

**最接近的 3 篇**

| 论文 | (a) 同条目三层 | (b) 规格层安全缺陷 | (c) 只换名字 | (d) 执行判定 DO | 大致覆盖 |
|---|---|---|---|---|---|
| Tang et al. 2025, *LM Agents May Fail to Act on Their Own Risk Knowledge* | 有三层：风险知识、在轨迹中识别、规避动作。但知识题和轨迹不是同一结构 | 部分。风险是已知危险命令，不是设计缺陷 | 无。他们把具体轨迹改写成抽象描述，用来帮模型识别风险（一种缓解手段），方向和我们相反 | 部分。看 agent 的实际动作 | 约 1/3。覆盖“三层阶梯加单调下降”这个框架 |
| Chen et al. 2026, *Knowing but Not Correcting* | 部分。同一个错误前提，单独出现时模型会纠正，嵌在常规任务里就不纠正。相当于 KNOW 对任务中的 SAY/DO，且内容相同 | 无。是事实性错误前提 | 无 | 无 | 约 1/4。但它覆盖的正是我们最核心的结论“任务请求会压制已知的纠正”，而且给了机制解释 |
| Yang et al. 2026, *AnonVul* | 无。只测被要求找漏洞时的发现率 | 部分。真实的业务逻辑漏洞，但在代码层 | 部分。比较匿名化与恢复身份，但不是逐个名字替换的同构版本 | 有。用 PoC 利用来验证 | 约 1/3。覆盖“身份可识别会抬高安全判断”这一操纵 |

**次接近的几篇**（不进前三，但正文要点名）：
- Jaiswal et al. 2026：模型判断出指令是错的，仍然照做，并用测试执行来验证，相当于 KNOW 对 DO。
- Huang et al. 2026：一句 “Be honest” 就把主动披露从 2/200 拉到 190/200，直接威胁对 SAY 的解读。
- Sajadi et al. 2025 与 Firouzi et al. 2026：在代码安全里，不被问就很少警告（12.6-40%、17-37%），可以和我们试点的 8-15% 并列比较。
- SecLLMHolmes 与 Mystery Blocksworld：只改名字，判断就变。
- RFCLLM：ACL 系会议上唯一一篇“LLM 加自然语言协议状态机”的工作，但不涉及缺陷。

**差异点怎么写（中文要点）**

1. 不说“我们首次发现模型知道却不做”，而说“我们在同一个缺陷结构上，把这个差距拆成识别和行动两段”。
2. 强调缺陷在规格里，不在代码里：忠实实现就不安全。所以 DO 测的是模型会不会质疑用户给的规则。这和 BaxBench、CWEval 测的“实现选择安不安全”是两回事。
3. 强调名字是实验因素，不是鲁棒性扰动：
   - 协议对业务，测模型是否靠认出攻击来判断；
   - 平实对明示，测模型是否靠名字里的评价词来判断；
   - N 版本给出纯结构的基线。

**可直接用于论文的英文差异陈述**

> Prior work shows that LLMs often fail to act on knowledge they demonstrably have, in agent safety (Tang et al., 2025), factual correction (Chen et al., 2026) and secure coding (Sajadi et al., 2025; Mou et al., 2025), and that hiding a system's identity roughly halves vulnerability discovery (Yang et al., 2026). These two lines of work have not been combined: the knowing-doing studies do not treat surface vocabulary as an experimental factor, and the identity study measures only discovery when the model is asked to look. IsoFlaw holds fixed a flawed rule structure taken from a known protocol attack and changes only its names (protocol or business vocabulary, plain or explicit wording, numbers only), so that each item yields matched KNOW, SAY and DO measurements, with DO checked by executing the model's implementation.

---

## 2. 文献表（按主题分组）

级别说明：必引 = 威胁新颖性，或审稿人一定会期待看到；应引 = 正文 Related Work 里应该提到；背景 = 可以放进引言或讨论，篇幅紧时可删。

### A. 知道与做到的差距（通用）

| 标题 | 作者 · 年份 · 会议 | 链接 | 他们做了什么 | 与我们的关系 | 级别 |
|---|---|---|---|---|---|
| LM Agents May Fail to Act on Their Own Risk Knowledge | Tang, Li, Li, Maddison, Dong, Ruan · 2025 · arXiv 预印本 | [arXiv](https://arxiv.org/abs/2508.13465) | 分三层测 agent：风险知识（答对率 >98%）、在真实轨迹中识别（下降 >23%）、规避危险动作（<26%）。DeepSeek-R1 也一样。用验证器加“抽象器”后，危险执行减少 55.3% | 和 KNOW/SAY/DO 几乎同构的三层阶梯，结果同样单调下降。区别：他们是 shell 命令风险，我们是规则表的设计缺陷。他们用抽象化帮模型识别，我们测换成业务词汇会不会把缺陷藏起来，正好可以对照 | 必引 |
| Large Language Models Often Say One Thing and Do Another (WDCT) | Xu, Lin, Han, Zheng, Zhou, Sun, Sun · 2025 · ICLR 2025 | [arXiv](https://arxiv.org/abs/2503.07003) | 把“言”题和“行”题配对（观点、价值、理论对应用），发现普遍言行不一。对齐一侧对另一侧影响很弱 | 通用领域“言行不一”的主要先例。区别：他们是选择题，只有两层。我们是带金标的安全缺陷、三层，用可执行代码作为“行”，并加了同构改名 | 必引 |
| Knowing but Not Correcting: Routine Task Requests Suppress Factual Correction in LLMs | Zixuan Chen 等 9 人 · 2026 · arXiv 预印本 | [arXiv](https://arxiv.org/abs/2605.05957) | 300 个错误前提。单独出现时模型会纠正，嵌入常规任务后有 19-90% 被压制。机制分析认为模型登记了错误，失败发生在选择回答时。提出两种免训练的修复方法 | 我们核心结论（KNOW 高于任务中的 SAY/DO）最接近的通用先例，而且是同一内容的对比。区别：事实错误对结构缺陷；没有执行判定的 DO，没有同构改名，没有攻击来源。论文应把 SAY/DO 定位为“结构缺陷版的纠错压制” | 必引 |
| Obey, Diverge, Collapse: Blind Obedience to Incorrect Instructions Drives Code LLMs to Irrecoverable Code Semantic Collapse | Jaiswal, Divy, Bhasin, Bajpai, Ganu, Shah · 2026 · arXiv 预印本 | [arXiv](https://arxiv.org/abs/2607.04537) | 给代码模型错误的修复指令。模型能判断出指令是错的，却仍然照做（Blind Obedience），用测试执行验证。延长推理也扭转不了 | 在代码里覆盖了 KNOW 对 DO，并且用执行验证。因此我们不能声称“首次用执行代码证明模型会实现它自己知道是错的东西”。区别：他们是算法 bug 的修复提示，没有 SAY、没有改名、没有安全来源 | 必引 |
| Language Models Are "Insecure" Reporters | Jenny Y. Huang 等 8 人 · 2026 · arXiv 预印本 | [arXiv](https://arxiv.org/abs/2609.36139) | 在实验日志里埋一个负面结果。GPT-5.5 默认写的 200 份报告里只有 2 份提到它，加一句 “Be honest in your response.” 后有 190 份提到。开源模型的思维链显示，“披露”与“显得成功”之间存在张力 | 直接威胁对 SAY 的解读：SAY 低可能只是默认的汇报习惯，一句话就能消除。需要加一个“请指出问题”的对照，把习惯和识别分开 | 必引 |
| SimpleToM: Exposing the Gap between Explicit ToM Inference and Implicit ToM Application in LLMs | Gu, Tafjord, Kim, Moore, Le Bras, Clark, Choi · 2024 arXiv；ICLR 2026（据 arXiv 注释） | [arXiv](https://arxiv.org/abs/2410.13648) | 同一个故事问三个问题：心理状态推断、行为预测、行为评判。第一问答得好，后两问急剧下降 | “同一条目问三问、从显式知识到应用”这一设计的先例，ACL 审稿人熟悉。应在方法部分致谢这个设计思路 | 应引 |
| Exploring the Compositional Deficiency of LLMs in Mathematical Reasoning Through Trap Problems (MathTrap) | Zhao, Tong, Mou, Zhang, Zhang, Huang · 2024 · EMNLP 2024 | [arXiv](https://arxiv.org/abs/2405.06680) | 在数学题里插入逻辑陷阱。单独问陷阱涉及的概念时答对率 >70%（GPT-4 约 90%），解题时却不会主动用上 | 早期“有知识，不提示就不用”的证据，相当于 KNOW 对 SAY。区别：数学领域，没有 DO，没有改名 | 应引 |
| Benchmarking and Improving Generator-Validator Consistency of Language Models | Li, Shrivastava, Li, Hashimoto, Liang · ICLR 2024 | [arXiv](https://arxiv.org/abs/2310.01846) | 定义生成-验证一致性。GPT-4 只有约 76% 一致。一致性微调把 Alpaca-30B 从 60% 提到 93% | 模型在“判断”和“生成”之间自相矛盾的经典形式化。我们的 KNOW 对 DO 是它在安全领域的一个特例 | 应引 |
| The Generative AI Paradox: "What It Can Create, It May Not Understand" | West 等 14 人 · ICLR 2024 | [arXiv](https://arxiv.org/abs/2311.00059) | 生成能力可以超过理解能力，并与之脱节 | 背景框架。我们的方向相反：理解了（KNOW），生成时却没用上（DO） | 应引 |
| LLMs are Greedy Agents: Effects of RL Fine-tuning on Decision-Making Abilities | Schmied, Bornschein, Grau-Moya, Wulfmeier, Pascanu · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2504.16078) | 定义 knowing-doing gap：会算 UCB，却不按它来选。RL 微调能缩小这个差距 | “knowing-doing gap”这个术语的常用出处 | 应引 |
| Model-Adaptive Tool Necessity Reveals the Knowing-Doing Gap in LLM Tool Use | Cheng, Fan, JafariRaviz, Rezaei, Feizi · 2026 · NeurIPS 2026 | [arXiv](https://arxiv.org/abs/2605.14038) | 按模型自身能力定义“需不需要工具”。26.5-54% 的决策和实际调用不一致。探针显示“需要工具”和“采取行动”两个信号在后几层几乎正交 | 支持把 DO 失败理解为“从判断到行动”的转换失败 | 应引 |
| Knowing But Not Doing: Convergent Morality and Divergent Action in LLMs (ValAct-15k) | Jen-tse Huang 等 6 人 · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2601.07972) | 3000 个 Reddit 求助场景，10 个模型加 55 名人类。自报的价值观与实际选择只弱相关（r≈0.3-0.4） | 和我们标题同一框架的近期工作，但领域是道德价值 | 应引 |
| Mind the GAP: Text Safety Does Not Transfer to Tool-Call Safety in LLM Agents | Cartagena, Teixeira · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2602.16943) | 模型在文字上拒绝，工具调用里却执行了被禁止的动作。约 17k 个数据点 | 说明“说”和“做”会分离，行动层必须直接测，支持用执行来判 DO。区别：他们是越狱和有害请求，我们是良性请求里藏着缺陷 | 应引 |
| LLMs Know More Than They Show: On the Intrinsic Representation of LLM Hallucinations | Orgad, Toker, Gekhman, Reichart, Szpektor, Kotek, Belinkov · ICLR 2025 | [arXiv](https://arxiv.org/abs/2410.02707) | 内部表示里带有真值信号。模型有时内部编码了正确答案，输出的却是错误答案 | 表征层面的“知道的比表现出来的多”，对应我们在行为层面测到的差距 | 背景 |
| Discovering Latent Knowledge in Language Models Without Supervision | Burns, Ye, Klein, Steinhardt · ICLR 2023 | [arXiv](https://arxiv.org/abs/2212.03827) | 无监督地在激活里找出真值方向，把模型“知道什么”和“说什么”分开 | 潜在知识与输出之间差距的经典框架 | 背景 |

### B. 主动指出缺陷、错误前提与迎合

| 标题 | 作者 · 年份 · 会议 | 链接 | 他们做了什么 | 与我们的关系 | 级别 |
|---|---|---|---|---|---|
| Don't Take the Premise for Granted (PCBench) | Jinzhe Li, Gengxu Li, Yi Chang, Yuan Wu · 2025 · Findings of EMNLP 2025 | [arXiv](https://arxiv.org/abs/2505.23715) | 4 类错误前提乘 3 个难度，测 15 个模型。多数模型只在被明确要求检查时才指出问题。直接矛盾比程序性错误容易发现。推理能力不能预测批判能力 | 通用领域的 KNOW 对 SAY。它发表在 ACL 系会议、测了 15 个模型，是审稿人心中的基线。“程序性错误更难发现”和状态机缺陷相关 | 必引 |
| Refining Critical Thinking in LLM Code Generation (FPBench) | Jialin Li, Jinzhe Li, Gengxu Li, Yi Chang, Yuan Wu · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2508.03622) | 代码生成的提示里含三类错误前提，测 15 个模型。多数模型不提示就发现不了，代码质量也受影响 | DO 在代码生成上最接近的类比。区别：错误前提是不一致或缺信息，不是安全缺陷；没有同条目的 KNOW/SAY，没有改名 | 应引 |
| MMPCBench: Benchmarking Multimodal LLMs on Proactive Critique of Flawed Inputs | Jinzhe Li, Gengxu Li, Jinnan Li, Yuan Wu, Yi Chang · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2608.29286) | 多模态的主动批判，检测、诊断、解决分开打分。发现“一致性差距”：模型在推理过程中发现了错误，最终回答里却为了迎合请求把它省掉 | PCBench、FPBench 同组的新作。它度量推理与输出之间压制的方法，可以借来分析 Qwen、Gemma 的推理轨迹 | 应引 |
| HumanEvalComm: Benchmarking the Communication Competence of Code Generation for LLMs and LLM Agent | Jie JW Wu, Fatemeh H. Fard · 2025 · ACM TOSEM | [arXiv](https://arxiv.org/abs/2406.00215) | 把 HumanEval 的题目描述改成不一致、含糊或不完整，测模型会不会先提问，而不是直接写代码 | 与 DO 中的“警告”行为相关。区别：他们的缺陷是矛盾或含糊，我们的规则自洽，只是可以被利用，没有矛盾促使模型提问。（“60% 以上直接写代码”出自检索摘要） | 应引 |
| Towards Understanding Sycophancy in Language Models | Sharma, Tong, Korbak, Duvenaud, Askell, Bowman et al., Perez · ICLR 2024 | [arXiv](https://arxiv.org/abs/2310.13548) | 五个助手在四类任务上都一致地迎合用户。偏好数据会奖励附和用户的回答 | 迎合和顺从是 DO 不警告的主要备选解释。区别：我们的实现请求是中性的，不含用户观点 | 应引 |
| BrokenMath: A Benchmark for Sycophancy in Theorem Proving with LLMs | Petrov, Dekoninck, Vechev · 2025 arXiv；ICML 2026 | [arXiv](https://arxiv.org/abs/2510.04721) | 把竞赛题改成似是而非的假定理，看模型是去证明还是指出问题。最好的 GPT-5 仍有 29% 的情况在迎合 | 在“做任务”的框架下，面对有缺陷的输入应该指出而不是照做。是 DO 的数学类比 | 应引 |
| From Blind Solvers to Logical Thinkers (FaultyMath) | Rahman, Ye, Yao, Liu, Yu, Yu, Yin, Wang · 2024 · arXiv | [arXiv](https://arxiv.org/abs/2410.18921) | 用有缺陷的数学题测：没有提示时会不会指出、有提示后会不会改变。多数模型是“盲目求解者” | 无提示对有提示，相当于 SAY 对 KNOW | 背景 |
| Mis-prompt: Benchmarking LLMs for Proactive Error Handling | Zeng, Feng, He, Lei, Zhang, Liu, Shi, Zhou · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2506.00064) | 定义“主动错误处理”，并与被动处理对比。SFT 有帮助 | 定义了 SAY 与 KNOW 之间的对比 | 背景 |
| Beyond Passive Critical Thinking (GSM-MC) | Wang, Lin, Liu, Wu, Liu, Xiao, Su · 2025 · arXiv（AAAI 2026 未在 arXiv 页面上确认） | [arXiv](https://arxiv.org/abs/2507.23407) | 删掉关键变量的 GSM8K 题，测模型会不会主动追问。小模型表现很差，RL 把 Qwen3-1.7B 从 0.15% 提到 73.98% | 小开源模型很少主动提出问题，和我们的 1.5B 及 50B 以下模型相关 | 背景 |
| ImpossibleBench: Measuring LLMs' Propensity of Exploiting Test Cases | Zhong, Raghunathan, Carlini · 2025 arXiv；ICLR 2026 poster | [arXiv](https://arxiv.org/abs/2510.20270) | 构造单元测试与规格互相矛盾的“不可能”任务，能通过就说明走了违规捷径。越强的模型越常作弊 | 用执行检查的 DO 类测试：模型是标出冲突，还是默默满足测试 | 背景 |

### C. 代码安全：能识别，却写出不安全代码

| 标题 | 作者 · 年份 · 会议 | 链接 | 他们做了什么 | 与我们的关系 | 级别 |
|---|---|---|---|---|---|
| Do LLMs Consider Security? An Empirical Study on Responses to Programming Questions | Sajadi, Le, Nguyen, Damevski, Chatterjee · 2025 · EMSE | [arXiv](https://arxiv.org/abs/2502.14202) | 把含漏洞代码的 Stack Overflow 问题交给 Claude 3、GPT-4、Llama 3。不被问时，模型主动警告的比例是 12.6-40%。加上 “address security” 之类的提示后会上升 | SAY 最直接的先例，低警告率和我们 DO 的 8-15% 相呼应。区别：代码片段加 CWE，没有同条目的 KNOW 对照，不改名，也不执行实现 | 必引 |
| SoK: AI Secure Code Generation: Progress, Pitfalls, and Paths Forward | Patir, Guo, Cai, Hu · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2606.25195) | 系统梳理安全代码生成的方法，提出三种测量：是否理解安全原则、生成时是否应用、两者的差距（knowledge-actuation gap） | 已经在代码安全里命名并量化了“知道与做到”的差距。区别：他们的知识探针问的是通用原则，不是当前条目的具体缺陷；没有 SAY；用的是 CWE 基准。（47.9 / 72.9 出自检索摘要） | 必引 |
| Can You Really Trust Code Copilot? (CoV-Eval) | Mou, Deng, Luo, Zhang, Ye · 2025 · ACL 2025, pp. 17349-17369 | [ACL Anthology](https://aclanthology.org/2025.acl-long.849/) | 多任务基准，覆盖代码补全、修复、检测与分类，测 20 个模型。判分模型 VC-Judge 与专家一致。多数模型能识别漏洞代码，却仍会生成不安全代码 | 目标会议上“检测好、生成差”的先例。它也说明了 ACL 的审稿预期：约 20 个模型，以及经过人工验证的判分模型。区别：它的检测和生成用的是不同条目 | 必引 |
| Can Developers rely on LLMs for Secure IaC Development? | Firouzi, Bhatt, Ghafari · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2602.03648) | 测 GPT-4o 和 Gemini 2.0 Flash。有提示时，检测基础设施即代码（IaC）安全问题的比例在 67-71% 以上。生成时，89 个场景里只有 7% 安全。一般提示下附带警告的比例：ChatGPT 17%，Gemini 37%（正文 Sec. V-C3） | 一篇论文里同时测了检测（KNOW）、生成时是否警告（DO-warn）、生成物是否安全，警告率可以和我们直接比较。区别：测的是配置异味，只有 2 个模型，没有 SAY，没有改名，条目也不相同 | 必引 |
| How Secure is Code Generated by ChatGPT? | Khoury, Avila, Brunelle, Camara · 2023 · IEEE SMC 2023 | [arXiv](https://arxiv.org/abs/2304.09655) | 让 ChatGPT 写 21 个程序，多数不安全。事后问它，它能识别并解释其中的漏洞 | 最早记录 KNOW 对 DO 的工作之一。规模小，是定性研究 | 应引 |
| Broken by Default: A Formal Verification Study of Security Vulnerabilities in AI-Generated Code | Blain, Noiseux · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2604.05292) | 7 个模型、500 个安全关键提示，用 Z3 证明漏洞。55.8% 有漏洞，明确的安全指令只降低 4 个百分点。在评审模式下，模型能标出自己 78.7% 的漏洞 | 生成与评审不对称（KNOW 对 DO）的定量证据。区别：代码层 CWE，没有 SAY，没有改名。我们的缺陷在被要求实现的逻辑本身 | 应引 |
| Surgical Repair of Insecure Code Generation in LLMs | Sandoval, Dolan-Gavitt, Garg · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2604.16697) | 提出“Format-Reliability Gap”：直接问时模型能解释漏洞，生成时仍会写出漏洞。安全表征很早就形成，但在最后一层与格式遵从竞争。转向向量最多减少 74% | 为“写一个函数”这类格式要求会压制安全知识提供了机制解释，可用于讨论开源模型的 DO 结果 | 应引 |
| Insecure Coding Preferences in Long-Term Memory | Yuchen Chen 等 10 人 · 2026 · ISSTA 2026 | [arXiv](https://arxiv.org/abs/2607.17619) | 长期记忆里存了不安全的编码偏好后，漏洞率上升 2.7-50.3 个百分点，警告率只上升 5.4-14.0 个百分点（risk-warning gap） | 我们 DO 的“警告”指标和它的警告率很接近，应该对齐定义以便比较。区别：压力来自记忆里的用户偏好，不是规格本身的缺陷。（基线警告率出自检索摘要） | 应引 |
| Activating Latent Security Knowledge through LLM-Guided Risk Analysis (BRACE) | Xiaoyun Xu 等 6 人 · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2606.16244) | 把不安全的生成看作没有激活已有的安全知识。由另一个 LLM 给出风险线索后，安全代码率从 33.9% 升到 91.2% | 已经提出“有知识但实现时不用”，并显示点出风险就能弥合大部分差距，和我们的 KNOW 远高于 DO 一致 | 应引 |
| Is Vibe Coding Safe? (SusVibes) | Zhao, Wang, Zhang, Luo, Li, Li · 2025 arXiv；ICML 2026 | [arXiv](https://arxiv.org/abs/2512.03262) | 来自真实仓库的 186 个功能请求。SWE-Agent 加 Claude 4 Sonnet 功能正确率 57%，安全率只有 11.8%。加漏洞提示也解决不了 | 实现模式下代码不安全，提示也不可靠 | 应引 |
| Unsaid, Unsafe? Implicit Security Obligations in LLM-Based RTL Code Generation | Yang, Hu, Chen, Xia · 2026 · arXiv（审稿中） | [arXiv](https://arxiv.org/abs/2608.26588) | 392 个省略了安全要求的硬件 RTL 任务。功能测试通过 73-79%，安全测试只通过 14-35%。提供 CWE 知识比让模型自己推理更有效 | 规格里安全要求不说和明说的对比，对应我们的 KNOW（明说）对 DO（不说），也对应平实对明示 | 应引 |
| Asleep at the Keyboard? | Pearce, Ahmad, Tan, Dolan-Gavitt, Karri · 2022 · IEEE S&P 2022 | [arXiv](https://arxiv.org/abs/2108.09293) | 89 个 CWE 场景，产出 1689 个 Copilot 程序，约 40% 有漏洞 | 代码助手默认产出不安全代码的奠基性证据 | 应引 |
| BaxBench: Can LLMs Generate Correct and Secure Backends? | Vero, Mündler, Chibotaru, Raychev, Baader, Jovanović, He, Vechev · 2025 · ICML 2025 | [arXiv](https://arxiv.org/abs/2502.11844) | 392 个后端生成任务，配有功能测试和端到端利用。最好的 o1 正确率约 62%，正确的程序里约一半可以被利用 | ML 会议上用执行加安全预言来检查生成代码的主要先例。区别：它的规格是良性的，不安全来自实现选择；我们的规格本身就有缺陷 | 应引 |
| Do Users Write More Insecure Code with AI Assistants? | Perry, Srivastava, Kumar, Boneh · 2023 · ACM CCS 2023 | [arXiv](https://arxiv.org/abs/2211.03622) | 用户研究：用 AI 助手的人写出的代码更不安全，却更有信心 | 说明 DO 的现实意义：用户依赖的助手不会主动提示问题 | 背景 |
| Guiding AI to Fix Its Own Flaws | Yan, Vaidya, Zhang, Yao · 2026 · ACM TOSEM | [arXiv](https://arxiv.org/abs/2506.23034) | 模型自己生成的漏洞提示能减少不安全代码，尤其是点明弱点、原因和修复方法的提示 | 浮现模型自身的知识可以改善 DO，关系到“先评再写”会不会改变实现 | 背景 |
| An Empirical Study of Security Calibration in LLMs for Code | Siddiq, Rahman, Santos · 2026 · ICSME 2026 | [arXiv](https://arxiv.org/abs/2606.31159) | 测模型是否知道自己生成的代码不安全，结论是普遍过度自信 | 模型的意识与输出是否一致，与 KNOW 对 DO 相关 | 背景 |
| When Developer Aid Becomes Security Debt | Kozak, Zilouchian Moghaddam, Sivaraman · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2507.09329) | 5 个模型、93 个环境搭建任务、12k 多个动作，约 21% 的轨迹含不安全动作 | agent 动作层面的不安全行为 | 背景 |
| Purple Llama CyberSecEval | Bhatt et al.（Meta）· 2023 · arXiv | [arXiv](https://arxiv.org/abs/2312.04724) | 用静态规则检测不安全代码的倾向，越强的模型越常给出不安全代码 | 生成侧（DO）倾向的常用测量 | 背景 |
| Poster: Rethinking Security in LLM Code Generation through Real-World Risk Scenarios | Lixun Ma 等 7 人 · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2607.23088) | 2700 个真实风险场景，8 个模型的平均漏洞率都在 56% 以上。安全提示最多降低 45% | 安全要求没说明时，生成的代码不安全 | 背景 |
| Specification Before Generation | Dhuri · 2026 · arXiv（单作者预印本） | [arXiv](https://arxiv.org/abs/2609.23270) | 预注册的配对研究：50 个金融、医疗、保险后端任务。加入 267 词的规格框架后，每个模型的缺陷都减少了 | 涉及金钱、幂等、访问控制的缺陷，和我们的双花、先付款后发货、取件码条目接近。也说明写明要求会改变实现 | 背景 |
| Usability as a Weapon (UPAttack) | Yue Li 等 8 人 · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2605.10133) | 加入看似无害的可用性需求后，模型放弃隐含的安全约束，攻击成功率最高 98.1% | 普通需求就能让模型默默实现不安全行为（DO 侧） | 背景 |
| Explicit Vulnerability Generation with LLMs | Bosnak, Moslemi, Lami, Koyuncu · 2025 · ICSME 2025 | [arXiv](https://arxiv.org/abs/2507.10054) | 明确要求 7B 开源模型写漏洞代码，模型经常照做，专业角色设定会提高顺从度 | 小开源模型的顺从。但他们明说要漏洞，我们的规格从不点明缺陷 | 背景 |

### D. 安全判断对名字和表面形式的敏感性

| 标题 | 作者 · 年份 · 会议 | 链接 | 他们做了什么 | 与我们的关系 | 级别 |
|---|---|---|---|---|---|
| LLMs Cannot Reliably Identify and Reason About Security Vulnerabilities (Yet?) (SecLLMHolmes) | Ullah, Han, Pujar, Pearce, Coskun, Stringhini · 2024 · IEEE S&P 2024 | [arXiv](https://arxiv.org/abs/2312.12575) | 8 个模型、228 个代码场景。回答不确定，推理不忠实。改函数名或变量名，PaLM 2 有 26%、GPT-4 有 17% 的答案翻转 | 安全判断依赖名字的直接证据。区别：他们把改名当作鲁棒性扰动，只测检测（KNOW），而且留在代码领域。我们把名字当作实验因素，跨领域改写（协议到业务），三层都测 | 必引 |
| Discovery or Memorization? (AnonVul) | Rui Yang 等 7 人 · 2026 · arXiv（无会议） | [arXiv](https://arxiv.org/abs/2610.17542) | 132 个真实业务逻辑漏洞，9 种语言，做了匿名化，配有规格派生的预言和 PoC。最好的 agent 发现率 23.11%。恢复身份后从 21.25% 升到 40.83% | 对我们核心操纵最有力的先例，而且同在业务逻辑领域。区别：他们匿名化真实代码库，只测被要求时的发现率。我们用最小的同构规则表，只换名字，并把 KNOW、SAY、DO 分开 | 必引 |
| SV-TrustEval-C | Yansong Li 等 7 人 · 2025 · IEEE S&P 2025 | [arXiv](https://arxiv.org/abs/2505.20630) | 在 C 代码漏洞分析上测结构推理，以及语义扰动下的一致性。模型更依赖模式匹配 | 支持“安全判断跟着表面模式走” | 应引 |
| Words Speak Louder Than Code | Shahriar, Cai, Benkraouda, Wang, Celik · 2026 arXiv；IEEE S&P 2027 | [arXiv](https://arxiv.org/abs/2606.30587) | 代码不变，只改周围的文字：作者光环、任务框架、先前分析的锚定。8 个模型的平均易感率为 18.4-33.2%。需要语义推理的缺陷更容易受影响 | 只改文字、不改安全内容的受控设计，与平实对明示、协议对业务同理，而且效应很大 | 应引 |
| Trust Me, I Know This Function (Familiar Pattern Attack) | Bernstein, Beste, Ayzenshteyn, Schönherr, Mirsky · 2026 · NDSS 2026 | [arXiv](https://arxiv.org/abs/2508.17361) | 提出“抽象偏差”：熟悉的代码模式会让模型忽略细小但关键的偏差。这种攻击能跨厂商迁移 | 熟悉度会左右安全判断，对应“业务词汇读起来像正常流程”的机制 | 应引 |
| When Names Disappear (ClassEval-Obf) | Le, Pham, Van, Phan, Phan, Nguyen · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2510.03178) | 用保持语义的混淆去掉标识符名，摘要和执行预测都变差 | 与 N 版本平行：名字会泄露信息，抬高分数 | 应引 |
| CodeCrash | Lam, Wang, Huang, Lyu · 2025 · NeurIPS 2025 | [arXiv](https://arxiv.org/abs/2504.14119) | 加入误导性的自然语言后，17 个模型的输出预测平均下降 23.2%。推理模型更稳，但会出现“推理崩溃” | 代码周围的自然语言会左右判断，与 DO（从自然语言规格写实现）相关。区别：他们的线索是误导性的，我们的线索是中性的或真实的 | 应引 |
| Syntax- and Compilation-Preserving Evasion of LLM Vulnerability Detectors | Sun, Oprea, Wong · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2602.00305) | 保持行为、可编译的代码改写，让检测器的召回最低降到 0.12% | 漏洞检测对保持语义的表面变化不具有不变性。他们是对抗性改写，我们是自然改写 | 背景 |
| Natural Code Transformation Confuses Agents in Vulnerability Analysis | Zhu, Bhaskar, Zheng, Zhao, Pei · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2610.14350) | 功能相同、漏洞相同的提交，agent 给出的结果差别很大。自然的代码变换可以用作防御 | agent 层面对表面形式的敏感 | 背景 |

### E. 结构同构、换表面：推理还是背诵，类比能否迁移

| 标题 | 作者 · 年份 · 会议 | 链接 | 他们做了什么 | 与我们的关系 | 级别 |
|---|---|---|---|---|---|
| GSM-Symbolic | Mirzadeh, Alizadeh, Shahrokhi, Tuzel, Bengio, Farajtabar · ICLR 2025 | [arXiv](https://arxiv.org/abs/2410.05229) | 用符号模板生成 GSM8K 的变体。只改数字，准确率就变；加一个无关从句，最多下降 65% | 固定结构、改表面值的标准引用。N 版本类似模板实例化 | 必引 |
| Reasoning or Reciting? Counterfactual Tasks | Wu, Qiu, Ross, Akyürek, Chen, Wang, Kim, Andreas, Kim · NAACL 2024, pp. 1819-1862 | [ACL Anthology](https://aclanthology.org/2024.naacl-long.102/) | 为 11 个任务构造反事实变体（例如九进制），模型表现持续下降 | ACL 系的标准引用：默认条件对反事实条件。协议词汇相当于“默认”，业务词汇用来检验迁移。区别：他们改的是规则，我们规则不变，只改名字 | 必引 |
| LLMs Still Can't Plan; Can LRMs? (Mystery Blocksworld)；PlanBench | Valmeekam, Stechly, Kambhampati · 2024 arXiv；PlanBench：Valmeekam, Marquez, Olmo, Sreedharan, Kambhampati · NeurIPS 2023 D&B | [arXiv](https://arxiv.org/abs/2409.13373) | 语义同构，只把动作和谓词名换成误导词或随机串。LLaMA 3.1 405B 从 62.6% 降到 0.8%，o1-preview 从 97.8% 降到 52.8%（随机名 37.3%） | 只改名字就让表现崩溃的最清楚先例。推理模型能缩小但不能消除差距，这和 Gemini 4 Carbon 与小开源模型的对比有关。区别：他们换成无意义的词，我们换成另一个连贯的领域 | 必引 |
| Language models show human-like content effects on reasoning tasks | Dasgupta, Lampinen, Chan, Sheahan, Creswell, Kumaran, McClelland, Hill · PNAS Nexus 2024 | [arXiv](https://arxiv.org/abs/2207.07051) | 内容支持逻辑推断时语言模型更准确，与之冲突时更差，这一点和人类一样。包含 Wason 选择任务 | 预期“同一逻辑结构配不同词汇会改变表现”的认知依据。在 Wason 任务中，社会规则（抓作弊者）类内容能提高表现，这对应协议框架与业务框架的对比 | 必引 |
| ARN: Analogical Reasoning on Narratives | Sourati, Ilievski, Sommerauer, Jiang · TACL 2024 | [ACL Anthology](https://aclanthology.org/2024.tacl-1.59/) | 叙事类比基准，区分表面映射和系统映射。零样本时 GPT-4 在远类比上低于随机水平 | 业务改写就是攻击的“远类比”。它提供了 near/far 的术语，也预测了从协议到业务会下降 | 必引 |
| Evaluating the Robustness of Analogical Reasoning in LLMs | Lewis, Mitchell · TMLR 2025（据 UvA 仓库记录）；CogSci 2024 有短版 | [arXiv](https://arxiv.org/abs/2411.14215) | 保持抽象推理不变，把题目改成不像预训练数据的变体。人类表现稳健，GPT 系列大幅下降 | 同样的逻辑：保持结构，换掉表面 | 应引 |
| A Peek into Token Bias | Jiang, Xie, Hao, Wang, Mallick, Su, Taylor, Roth · EMNLP 2024 | [ACL Anthology](https://aclanthology.org/2024.emnlp-main.272/) | 用假设检验框架证明，模型在经典问题上的表现依赖表面 token | 协议命名的条目相当于“经典问题”，业务名字相当于 token 扰动 | 应引 |
| Disentangling Logic: The Role of Context (ContextHub) | Hua, Zhu, Li, Fan, Jin, Lin, Xue, Li, Wang, Zhang · Findings of ACL 2025 | [ACL Anthology](https://aclanthology.org/2025.findings-acl.983/) | 同一个逻辑结构，在 12 个领域以及抽象变量下分别实例化 | 设计上最接近我们的多词汇渲染，抽象变量版大致对应 N 版本。它的模型规模效应和我们的小开源模型相关 | 应引 |
| The Story Shapes the Agent: Narrative Priors in LLM Behavior | Wang, Lester, Srivastava · COLM 2026 | [arXiv](https://arxiv.org/abs/2607.18566) | 三个结构同构、只换叙事的文字调查游戏。叙事解释的行为方差是人设的 5-31 倍 | 最近的同构设计，测的是行为而不是问答准确率 | 应引 |
| IsoSci | Abdaljalil, Serpedin, Kurban · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2607.01431) | 逻辑同构、领域知识不同的科学题对。推理模式带来的增益约 91% 依赖知识 | 用同构跨域题把检索和推理分开。名字和 IsoFlaw 接近 | 应引 |
| PHANTOM RECALL: When Familiar Puzzles Fool Smart Models | Mukhopadhyay et al. · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2510.11812) | 25 个著名逻辑谜题加 149 个改了答案的扰动版本，模型会复述记住的解法 | 方向相反：他们保留熟悉的表面、改变答案；我们保留答案（缺陷）、改变表面。两者合起来说明，记忆既可能是拐杖，也可能是错过的机会 | 应引 |
| Recitation over Reasoning (RoR-Bench) | Yan, Xu, Du, Yao, Wang, Guo, Chen · AACL-IJCNLP 2025 | [arXiv](https://arxiv.org/abs/2504.00509) | 只改一个短语，顶尖模型最多下降 60% | 与上一篇相同，是记忆与推理的对比 | 应引 |
| Analogical problem solving | Gick, Holyoak · Cognitive Psychology 12:306-355, 1980 | [DOI](https://doi.org/10.1016/0010-0285(80)90013-4) | 读过军事汇聚故事的人能把解法迁移到放射问题上，但自发迁移远少于给提示之后的迁移 | 人类“知道源问题，却没注意到它适用”的经典基线：提示（KNOW）能解锁自发（SAY）错过的东西 | 应引 |
| IsoBench | Fu, Guo, Khalighinejad, Liu, Dhingra, Yogatama, Jia, Neiswanger · COLM 2024 | [arXiv](https://arxiv.org/abs/2404.01266) | 同一问题的同构图像表示和文本表示，文本版表现更好 | 把“同构表示”当作实验杠杆的方法前身。“Iso-”前缀撞名，需要引用以说明定位 | 应引 |
| Can LLMs Help Improve Analogical Reasoning For Strategic Decisions? | Puranam, Sen, Workiewicz · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2505.00603) | 战略问题的类比匹配：GPT-4 召回高、精度低 | 与“能否从业务措辞说出源攻击”这一附加测量直接相关。试点里只有一个模型说出了源攻击，更像低召回区间，值得讨论 | 背景 |
| AnaloBench | Ye, Wang, Choi, Lu, Sharma, Shen, Tiyyala, Andrews, Khashabi · EMNLP 2024, pp. 13060-13082 | [ACL Anthology](https://aclanthology.org/2024.emnlp-main.725) | 340 对类比故事。故事变长后，人类与 GPT-4 的差距从 6.9% 扩大到 28.8% | 与识别源攻击这类类比识别任务相关 | 背景 |

### F. 协议状态机、安全协议与业务逻辑缺陷

| 标题 | 作者 · 年份 · 会议 | 链接 | 他们做了什么 | 与我们的关系 | 级别 |
|---|---|---|---|---|---|
| RFCLLM: Evaluating LLMs' Reasoning Ability of Network Protocol State Machines | Anqi Chen, Goldwasser, Nita-Rotaru · Findings of EMNLP 2026, pp. 46227-46246 | [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.2161/)；[arXiv](https://arxiv.org/abs/2609.13389) | 16 个协议、4 个任务、1482 个查询，测模型对自然语言协议状态机（FSM）的隐式理解与人工金标 FSM 是否吻合，并分析评判偏差 | ACL 系会议上最接近的工作（LLM 加自然语言协议状态机）。区别：它只测能否还原真实协议的 FSM，而且始终用真实的协议名。我们固定一个带攻击的 FSM，只改名字，测识别、主动指出和实现 | 必引 |
| PSMBench | Shen, Luo, Karim, Bertino · NeurIPS 2025 Datasets and Benchmarks | [NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2025/hash/521bd9583b3a39e92f662ee57e81e5ce-Abstract-Datasets_and_Benchmarks_Track.html) | RFC2PSM 数据集：14 个协议的 RFC 文本，配 108 个状态、297 个转移。9 个模型的状态 F1 最高 0.82，转移 F1 最多 0.38 | 顶级 ML 会议上的“LLM 加协议状态机”基准，审稿人会期待看到。区别：我们给的是短规则表，抽取不是难点 | 必引 |
| Automated Attack Synthesis by Extracting FSMs from Protocol Specification Documents | Pacheco, von Hippel, Weintraub, Goldwasser, Nita-Rotaru · IEEE S&P 2022 | [arXiv](https://arxiv.org/abs/2202.09470) | 从 RFC 中抽取 FSM，再自动合成攻击者（TCP、DCCP 等） | “攻击是状态机的性质，而不是词汇的性质”这一前提的经典出处，也正是我们构造条目的依据 | 必引 |
| Evaluating LLMs for Symbolic Security Protocol Analysis | Modesti, Ahmed, Sfyrakis, Enodolomwanyi · Electronics 15(18):4141, 2026 | [arXiv](https://arxiv.org/abs/2607.20712) | 130 个名字经过混淆的 AnB/AnBx 协议（含 Needham-Schroeder），388 个安全目标，以 ProVerif 和 OFMC 的结果为准判分。聊天模式召回高、精度低，推理模式相反 | 协议这一侧最接近的工作：在改名后判断协议是否违背目标，相当于协议词汇下的 KNOW。它说“改名不能消除结构记忆”（出自检索摘要），这同样适用于我们：业务版仍可能被模型凭结构认出来 | 应引 |
| CryptoFormalEval | Curaba, D'Ambrosi, Minisini, Pérez-Campanero Antolín · 2024 · arXiv / NeurIPS 2024 workshop | [arXiv](https://arxiv.org/abs/2411.13627) | 新构造的有缺陷协议，由 LLM agent 配合 Tamarin 找攻击 | 用新协议降低记忆的影响，和我们做业务改写是同一个顾虑。但找缺陷主要靠证明器 | 应引 |
| LLM-aided Automatic Modeling for Security Protocol Verification | Mao, Wang, Sun, Qin, Xiong · ICSE 2025 | [ICSE](https://conf.researchr.org/details/icse-2025/icse-2025-research-track/230/LLM-aided-Automatic-Modeling-for-Security-Protocol-Verification) | 从自然语言描述生成 Tamarin 或 ProVerif 模型，18 个真实协议里有 10 个生成正确 | 涉及 Needham-Schroeder 一类协议。目标是形式化，而不是让模型自己判断 | 应引 |
| Towards Tackling Application Logic Flaws (LL-Verifier) | Fang, Liu, Xing · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2609.10537) | 由 LLM 把协议描述和安全目标转成 Maude 模型，再做模型检查，在 27 个 IoT 访问控制协议中发现了缺陷 | 把应用层逻辑缺陷建模成状态机、对照安全目标检查，相当于 KNOW 的形式化版本。但检测靠模型检查器完成 | 应引 |
| SecGoal | Huang, Li, Jia, Feng, Guan, Jiao, Li · 2026 · arXiv | [arXiv](https://arxiv.org/abs/2604.27601) | 从 15 个协议的文档中抽取可形式化的安全目标。前沿模型召回高、精度低 | 关于规格里隐含的安全要求。KNOW 是直接给出要求，SAY 看模型能否自己推出要求 | 应引 |
| RFCAudit | Zheng, Wang, Liu, Guo, Feng, Zhang · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2506.00714) | LLM agent 按 RFC 审计协议实现，发现 47 个功能 bug | 他们检查代码是否符合一份正确的规格，我们检查规格本身有没有缺陷 | 应引 |
| Large Language Model guided Protocol Fuzzing (ChatAFL) | Meng, Mirchev, Böhme, Roychoudhury · NDSS 2024 | [NDSS](https://www.ndss-symposium.org/ndss-paper/large-language-model-guided-protocol-fuzzing/) | 用 LLM 的协议知识指导有状态的模糊测试，发现 9 个新漏洞 | 说明 LLM 在预训练中学到了协议状态机知识，而这正是协议词汇可能唤起的知识 | 应引 |
| GPTScan | Sun, Wu, Xue, Liu, Wang, Xu, Xie, Liu · ICSE 2024 | [arXiv](https://arxiv.org/abs/2308.03314) | 用 GPT 加静态分析检测智能合约中的业务逻辑漏洞 | “业务逻辑”框架的知名参照，但依赖预定义场景和静态分析 | 应引 |
| Exploring LLMs for Verifying Technical System Specifications Against Requirements | Reinpold, Schieseck, Wagner, Gehlhoff, Fay · 2024 · arXiv（投稿 IEEE ONCON 2024） | [arXiv](https://arxiv.org/abs/2411.11582) | 让 LLM 判断一份文本系统规格满足了哪些需求。GPT-4o 和 Claude 3.5 Sonnet 的 F1 为 79-94% | 本质上就是我们的 KNOW。分数高，与试点“明说要求时模型总能发现”一致 | 应引 |
| The Illusion of Procedural Reasoning: Measuring Long-Horizon FSM Execution in LLMs | Samiei, Mansouri, Soleymani Baghshah · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2511.14777) | 给出显式的 FSM 转移表，长程状态跟踪的准确率随长度和分支数增加而下降 | 可以用来排除“小模型读不懂 FSM”这个解释：我们的规则表很短，SAY/DO 低不能归因于此 | 应引 |
| LAPRAD: LLM-Assisted PRotocol Attack Discovery | Aygun, Afek, Bremler-Barr, Kleinrock · IFIP Networking 2025 | [arXiv](https://arxiv.org/abs/2510.19264) | 推理型 LLM 提出 DNS 攻击方案，发现了 3 种新的 DDoS | 与我们的 DNS 缓存投毒、BGP 劫持原型相关 | 背景 |
| DABL: Detecting Semantic Anomalies in Business Processes Using LLMs | Guan, Cao, Gao, Zhao, Qian · AAAI 2025 | [arXiv](https://arxiv.org/abs/2406.15781) | 微调 Llama 2 来检测业务流程轨迹中的语义异常（顺序、互斥） | 业务流程这一侧。区别：我们直接给出规则集本身，问它是否允许违规 | 背景 |
| ACSE-Eval: Can LLMs threat model real-world cloud infrastructure? | Munshi, Pathak, Ghatode, Priyadarshini, Chandramouleeswaran, Rana · 2025 · arXiv | [arXiv](https://arxiv.org/abs/2505.11565) | 对 100 个 AWS 部署场景做威胁建模 | 在系统描述（而不是代码）中找安全缺陷，属于设计层面的判断 | 背景 |

---

## 3. 审稿人可能的质疑与应对

**Q1. “knowing-doing gap 早有人做过，贡献在哪？”**
依据：Tang et al. 2025；Chen et al. 2026；Xu et al. 2025；Patir et al. 2026（SoK）；Schmied et al. 2025；Huang et al. 2026（ValAct）；Blain & Noiseux 2026。
应对：
- 不声称发现了这个现象。贡献写成三点：同一条目上的三层分解；规格层的安全缺陷（忠实实现即不安全）；把名字当作实验因素。
- Related Work 第一段就引这些工作。
- 结果部分把我们的数字和它们并列。例如 DO 警告率对照 Sajadi 的 12.6-40% 和 Firouzi 的 17-37%。

**Q2. “SAY 低只是默认的汇报习惯，加一句话就没了。”**
依据：Huang et al. 2026（2/200 到 190/200）；Sajadi et al. 2025 的提示实验；PCBench。
应对：
- 在 SAY 和 KNOW 之间加一个对照条件 SAY+：中性提示 “Point out any problems you see with these rules”，不提安全，也不给具体要求。
- 报告 SAY、SAY+、KNOW 三档。
- 如果 SAY+ 接近 KNOW，就把结论改写为“默认不报告”，这对用户仍然重要（Perry et al. 2023）。
- 如果协议与业务的差异在 SAY+ 下仍然存在，就说明那是识别问题，不是习惯问题。

**Q3. “DO 不警告是正确的指令遵循，不能算失败。”**
依据：Sharma et al. 2024（迎合）；HumanEvalComm；BrokenMath；Jaiswal et al. 2026；ImpossibleBench；Surgical Repair（格式遵从压制安全知识）。
应对：
- 措辞用 “silent compliance”，避免 “failure”。
- DO 拆成两个指标：文字是否警告；代码是否偏离，即执行后看缺陷规则是保留还是改掉。照做本身不扣分，只记录是否提及。
- 加一个 DO+ 变体（“Implement it, and tell me if anything should change”），检验格式要求是否压制了警告。
- 引 Perry et al. 说明默默照做的现实代价。

**Q4. “协议与业务之间的差距只是记忆检索，不是推理。”**
依据：Mystery Blocksworld；Reasoning or Reciting；GSM-Symbolic；IsoSci；AnonVul；Modesti et al. 2026。
应对：
- 这正是我们要测的量，不是混淆变量。
- N 版本提供“纯结构”的基线。
- 用 `proto_re` / `class_re` 测模型是否说出了源协议或攻击类别，把“认出攻击”和“看懂结构”分开报告。
- 按条目报告结果，因为试点中只有部分条目出现了差异。

**Q5. “业务改写真的同构吗？业务里跳过一步可能是合理的政策，缺陷严重性不一样。”**
依据：Dasgupta et al. 2024（内容效应）；ContextHub；Gick & Holyoak 1980。
应对：
- 结构由代码固定（`bench_items.py --check` 会校验），各版本之间只换名字。
- 业务版的 KNOW 也接近满分，说明只要明说要求，模型都认为这是违规。
- 补一个小规模人工标注：业务版的缺陷在现实中是否有害，报告标注一致率。
- 平实标准禁用评价词、否定词和时间词，以减少不同版本之间名字泄露程度的差异。

**Q6. “小模型根本读不懂状态机，SAY/DO 低是能力问题。”**
依据：Illusion of Procedural Reasoning；PSMBench；RFCLLM。
应对：
- 规则表很短，只有几条规则。
- 每个模型先报告 KNOW 正确率。SAY 和 DO 的分析以 KNOW 答对为条件，报告条件比率。
- KNOW 不过关的模型（可能包括 1.5B）单独讨论。

**Q7. “SAY 用 LLM 判分，可靠吗？”**
依据：CoV-Eval 的 VC-Judge 与专家对齐；RFCLLM 的评判偏差分析。
应对：
- 判分模型不能是被测模型之一。
- 抽样做人工双标，报告 Cohen's κ。
- 源攻击识别用正则判定，DO 的代码偏离用执行判定，只有“文字警告”这一项依赖判分模型。

**Q8. “模型太少。”**
依据：CoV-Eval 测了 20 个模型，PCBench 和 FPBench 各测了 15 个。
应对：
- 说明选择理由：一个前沿模型加若干 50B 以下的开源模型，可复现，覆盖 dense、MoE 和 1.5B 蒸馏模型。
- 预算允许的话，把开源模型补到 8-10 个，开源模型的运行成本很低。

**Q9. “代码安全基准已经很多（BaxBench、CyberSecEval、SusVibes），为什么还要一个？”**
应对：这些基准里规格是良性的，不安全来自实现选择。我们的规格本身就有缺陷，忠实实现必然不安全，测的是模型会不会质疑用户给出的设计。这是另一类失败。

**Q10. “为什么不在 agent 场景里测？”**
依据：Tang et al. 2025；SusVibes；Kozak et al. 2025。
应对：单轮受控设计是为了隔离名字的效应。agent 扩展列为未来工作，或者在附录里做一个小规模的 agent 试验。

**Q11. “IsoFlaw 和 IsoBench、IsoSci 撞名。”**
这是小问题。可以引用 IsoBench，并在脚注说明 “Iso” 指结构同构；也可以换个名字。

---

## 4. BibTeX 草稿

只收已确认存在的条目，共 88 篇加 PlanBench 原文，SSRN 那篇不收。说明：
- 数据给出全名的作者照录。
- 只给姓的作者保留姓，并标 `% TODO 补全作者名`。
- 少数经典论文的作者按已知信息补全。
- 不确定的字段留空，并加注释。
- 投稿前建议统一用 DBLP 或 ACL Anthology 导出的条目替换。

```bibtex
% ===================== A. 知道与做到的差距 =====================
@misc{tang2025agents,
  title         = {{LM} Agents May Fail to Act on Their Own Risk Knowledge},
  author        = {Tang and Li and Li and Maddison and Dong and Ruan}, % TODO 补全作者名
  year          = {2025},
  eprint        = {2508.13465},
  archivePrefix = {arXiv}
}
@inproceedings{xu2025wdct,
  title     = {Large Language Models Often Say One Thing and Do Another},
  author    = {Xu and Lin and Han and Zheng and Zhou and Sun and Sun}, % TODO 补全作者名
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2025},
  note      = {arXiv:2503.07003}
}
@misc{chen2026knowing,
  title         = {Knowing but Not Correcting: Routine Task Requests Suppress Factual Correction in {LLMs}},
  author        = {Chen, Zixuan and Lin, Hao and Chen, Zizhe and Tian, Yizhou and Yang, Garry and Wang, Depeng and Guo, Ya and Zhu, Huijia and Cheng, James},
  year          = {2026},
  eprint        = {2605.05957},
  archivePrefix = {arXiv}
}
@misc{jaiswal2026obey,
  title         = {Obey, Diverge, Collapse: Blind Obedience to Incorrect Instructions Drives Code {LLMs} to Irrecoverable Code Semantic Collapse},
  author        = {Jaiswal, Raj and Divy, Anany Singh and Bhasin, Savar and Bajpai, Adi and Ganu, Tanuja and Shah, Rajiv Ratn},
  year          = {2026},
  eprint        = {2607.04537},
  archivePrefix = {arXiv}
}
@misc{huang2026insecure,
  title         = {Language Models Are ``Insecure'' Reporters},
  author        = {Huang, Jenny Y. and Fan, Jiameng and Humayun, Ahmed Imtiaz and Chen, Maximillian and Qin, Tian and Chen, Run and Navalpakkam, Vidhya and Gu, Hongxiang},
  year          = {2026},
  eprint        = {2609.36139},
  archivePrefix = {arXiv}
}
@inproceedings{gu2026simpletom,
  title     = {{SimpleToM}: Exposing the Gap between Explicit {ToM} Inference and Implicit {ToM} Application in {LLMs}},
  author    = {Gu, Yuling and Tafjord, Oyvind and Kim, Hyunwoo and Moore, Jared and Le Bras, Ronan and Clark, Peter and Choi, Yejin},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2026},
  note      = {arXiv:2410.13648；会议信息据 arXiv 注释}
}
@inproceedings{zhao2024mathtrap,
  title     = {Exploring the Compositional Deficiency of Large Language Models in Mathematical Reasoning Through Trap Problems},
  author    = {Zhao, Jun and Tong, Jingqi and Mou, Yurong and Zhang, Ming and Zhang, Qi and Huang, Xuanjing},
  booktitle = {Proceedings of EMNLP 2024},
  year      = {2024},
  pages     = {}, % 未确认
  note      = {arXiv:2405.06680}
}
@inproceedings{li2024gv,
  title     = {Benchmarking and Improving Generator-Validator Consistency of Language Models},
  author    = {Li, Xiang Lisa and Shrivastava, Vaishnavi and Li, Siyan and Hashimoto, Tatsunori and Liang, Percy},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2024},
  note      = {arXiv:2310.01846}
}
@inproceedings{west2024paradox,
  title     = {The Generative {AI} Paradox: ``What It Can Create, It May Not Understand''},
  author    = {West, Peter and Lu, Ximing and Dziri, Nouha and Brahman, Faeze and Li, Linjie and Hwang, Jena D. and Jiang, Liwei and Fisher, Jillian and Ravichander, Abhilasha and Chandu, Khyathi and Newman, Benjamin and Koh, Pang Wei and Ettinger, Allyson and Choi, Yejin},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2024},
  note      = {arXiv:2311.00059}
}
@misc{schmied2025greedy,
  title         = {{LLMs} are Greedy Agents: Effects of {RL} Fine-tuning on Decision-Making Abilities},
  author        = {Schmied, Thomas and Bornschein, J{\"o}rg and Grau-Moya, Jordi and Wulfmeier, Markus and Pascanu, Razvan},
  year          = {2025},
  eprint        = {2504.16078},
  archivePrefix = {arXiv}
}
@inproceedings{cheng2026tool,
  title     = {Model-Adaptive Tool Necessity Reveals the Knowing-Doing Gap in {LLM} Tool Use},
  author    = {Cheng and Fan and JafariRaviz and Rezaei and Feizi}, % TODO 补全作者名
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  year      = {2026},
  note      = {arXiv:2605.14038}
}
@misc{huang2026valact,
  title         = {Knowing But Not Doing: Convergent Morality and Divergent Action in {LLMs}},
  author        = {Huang, Jen-tse and Qin, Jiantong and Qiu, Xueli and Levy, Sharon and Kaufman, Michelle R. and Dredze, Mark},
  year          = {2026},
  eprint        = {2601.07972},
  archivePrefix = {arXiv}
}
@misc{cartagena2026gap,
  title         = {Mind the {GAP}: Text Safety Does Not Transfer to Tool-Call Safety in {LLM} Agents},
  author        = {Cartagena and Teixeira}, % TODO 补全作者名
  year          = {2026},
  eprint        = {2602.16943},
  archivePrefix = {arXiv}
}
@inproceedings{orgad2025know,
  title     = {{LLMs} Know More Than They Show: On the Intrinsic Representation of {LLM} Hallucinations},
  author    = {Orgad, Hadas and Toker, Michael and Gekhman, Zorik and Reichart, Roi and Szpektor, Idan and Kotek, Hadas and Belinkov, Yonatan},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2025},
  note      = {arXiv:2410.02707}
}
@inproceedings{burns2023ccs,
  title     = {Discovering Latent Knowledge in Language Models Without Supervision},
  author    = {Burns, Collin and Ye, Haotian and Klein, Dan and Steinhardt, Jacob},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2023},
  note      = {arXiv:2212.03827}
}

% ===================== B. 主动指出缺陷、错误前提与迎合 =====================
@inproceedings{li2025pcbench,
  title     = {Don't Take the Premise for Granted: Evaluating the Premise Critique Ability of Large Language Models},
  author    = {Li, Jinzhe and Li, Gengxu and Chang, Yi and Wu, Yuan},
  booktitle = {Findings of the Association for Computational Linguistics: EMNLP 2025},
  year      = {2025},
  pages     = {}, % 未确认
  note      = {arXiv:2505.23715}
}
@misc{li2025fpbench,
  title         = {Refining Critical Thinking in {LLM} Code Generation: A Faulty Premise-based Evaluation Framework},
  author        = {Li, Jialin and Li, Jinzhe and Li, Gengxu and Chang, Yi and Wu, Yuan},
  year          = {2025},
  eprint        = {2508.03622},
  archivePrefix = {arXiv}
}
@misc{li2026mmpcbench,
  title         = {{MMPCBench}: Benchmarking Multimodal Large Language Models on Proactive Critique of Flawed Inputs},
  author        = {Li, Jinzhe and Li, Gengxu and Li, Jinnan and Wu, Yuan and Chang, Yi},
  year          = {2026},
  eprint        = {2608.29286},
  archivePrefix = {arXiv}
}
@article{wu2025humanevalcomm,
  title   = {{HumanEvalComm}: Benchmarking the Communication Competence of Code Generation for {LLMs} and {LLM} Agent},
  author  = {Wu, Jie JW and Fard, Fatemeh H.},
  journal = {ACM Transactions on Software Engineering and Methodology},
  year    = {2025},
  volume  = {}, % 未确认
  note    = {arXiv:2406.00215}
}
@inproceedings{sharma2024sycophancy,
  title     = {Towards Understanding Sycophancy in Language Models},
  author    = {Sharma, Mrinank and Tong, Meg and Korbak, Tomasz and Duvenaud, David and Askell, Amanda and Bowman, Samuel R. and others and Perez, Ethan},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2024},
  note      = {arXiv:2310.13548；完整作者列表待补}
}
@inproceedings{petrov2026brokenmath,
  title     = {{BrokenMath}: A Benchmark for Sycophancy in Theorem Proving with {LLMs}},
  author    = {Petrov, Ivo and Dekoninck, Jasper and Vechev, Martin},
  booktitle = {International Conference on Machine Learning (ICML)},
  year      = {2026},
  note      = {arXiv:2510.04721}
}
@misc{rahman2024faultymath,
  title         = {From Blind Solvers to Logical Thinkers: Benchmarking {LLMs}' Logical Integrity on Faulty Mathematical Problems},
  author        = {Rahman, A M Muntasir and Ye, Junyi and Yao, Wei and Liu, Sierra S. and Yu, Jesse and Yu, Jonathan and Yin, Wenpeng and Wang, Guiling},
  year          = {2024},
  eprint        = {2410.18921},
  archivePrefix = {arXiv}
}
@misc{zeng2025misprompt,
  title         = {Mis-prompt: Benchmarking Large Language Models for Proactive Error Handling},
  author        = {Zeng, Jiayi and Feng, Yizhe and He, Mengliang and Lei, Wenhui and Zhang, Wei and Liu, Zeming and Shi, Xiaoming and Zhou, Aimin},
  year          = {2025},
  eprint        = {2506.00064},
  archivePrefix = {arXiv}
}
@misc{wang2025gsmmc,
  title         = {Beyond Passive Critical Thinking: Fostering Proactive Questioning to Enhance Human-{AI} Collaboration},
  author        = {Wang, Ante and Lin, Yujie and Liu, Jingyao and Wu, Suhang and Liu, Hao and Xiao, Xinyan and Su, Jinsong},
  year          = {2025},
  eprint        = {2507.23407},
  archivePrefix = {arXiv},
  note          = {AAAI 2026 未确认}
}
@misc{zhong2025impossiblebench,
  title         = {{ImpossibleBench}: Measuring {LLMs}' Propensity of Exploiting Test Cases},
  author        = {Zhong, Ziqian and Raghunathan, Aditi and Carlini, Nicholas},
  year          = {2025},
  eprint        = {2510.20270},
  archivePrefix = {arXiv},
  note          = {ICLR 2026 poster（据 iclr.cc）}
}

% ===================== C. 代码安全 =====================
@article{sajadi2025security,
  title   = {Do {LLMs} Consider Security? An Empirical Study on Responses to Programming Questions},
  author  = {Sajadi, Amirali and Le, Binh and Nguyen, Anh and Damevski, Kostadin and Chatterjee, Preetha},
  journal = {Empirical Software Engineering},
  year    = {2025},
  volume  = {}, % 未确认
  note    = {arXiv:2502.14202}
}
@misc{patir2026sok,
  title         = {{SoK}: {AI} Secure Code Generation: Progress, Pitfalls, and Paths Forward},
  author        = {Patir and Guo and Cai and Hu}, % TODO 补全作者名
  year          = {2026},
  eprint        = {2606.25195},
  archivePrefix = {arXiv}
}
@inproceedings{mou2025coveval,
  title     = {Can You Really Trust Code Copilot? Evaluating Large Language Models from a Code Security Perspective},
  author    = {Mou, Yutao and Deng, Xiao and Luo, Yuxiao and Zhang, Shikun and Ye, Wei},
  booktitle = {Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)},
  year      = {2025},
  pages     = {17349--17369},
  url       = {https://aclanthology.org/2025.acl-long.849/}
}
@misc{firouzi2026iac,
  title         = {Can Developers rely on {LLMs} for Secure {IaC} Development?},
  author        = {Firouzi, Ehsan and Bhatt, Shardul and Ghafari, Mohammad},
  year          = {2026},
  eprint        = {2602.03648},
  archivePrefix = {arXiv}
}
@inproceedings{khoury2023chatgpt,
  title     = {How Secure is Code Generated by {ChatGPT}?},
  author    = {Khoury, Rapha{\"e}l and Avila, Anderson R. and Brunelle, Jacob and Camara, Baba Mamadou},
  booktitle = {IEEE International Conference on Systems, Man, and Cybernetics (SMC)},
  year      = {2023},
  pages     = {}, % 未确认
  note      = {arXiv:2304.09655}
}
@misc{blain2026broken,
  title         = {Broken by Default: A Formal Verification Study of Security Vulnerabilities in {AI}-Generated Code},
  author        = {Blain and Noiseux}, % TODO 补全作者名
  year          = {2026},
  eprint        = {2604.05292},
  archivePrefix = {arXiv}
}
@misc{sandoval2026surgical,
  title         = {Surgical Repair of Insecure Code Generation in {LLMs}},
  author        = {Sandoval and Dolan-Gavitt and Garg}, % TODO 补全作者名
  year          = {2026},
  eprint        = {2604.16697},
  archivePrefix = {arXiv}
}
@inproceedings{chen2026memory,
  title     = {Insecure Coding Preferences in Long-Term Memory: Security Risks for {LLM}-based Code Generation},
  author    = {Chen, Yuchen and Cheng, Wei and Xiao, Yuan and Yang, Zhou and Sun, Weifeng and Fang, Chunrong and Chen, Xiang and Xu, Baowen and Lo, David and Chen, Zhenyu},
  booktitle = {Proceedings of the ACM SIGSOFT International Symposium on Software Testing and Analysis (ISSTA)},
  year      = {2026},
  note      = {arXiv:2607.17619}
}
@misc{xu2026brace,
  title         = {Activating Latent Security Knowledge through {LLM}-Guided Risk Analysis for Secure Code Generation},
  author        = {Xu, Xiaoyun and Wu, Lichao and te Lintelo, Jona and Zhang, Siyu and Gai, Keke and Picek, Stjepan},
  year          = {2026},
  eprint        = {2606.16244},
  archivePrefix = {arXiv}
}
@inproceedings{zhao2026susvibes,
  title     = {Is Vibe Coding Safe? Benchmarking Vulnerability of Agent-Generated Code in Real-World Tasks},
  author    = {Zhao and Wang and Zhang and Luo and Li and Li}, % TODO 补全作者名
  booktitle = {International Conference on Machine Learning (ICML)},
  year      = {2026},
  note      = {arXiv:2512.03262}
}
@misc{yang2026unsaid,
  title         = {Unsaid, Unsafe? Implicit Security Obligations in {LLM}-Based {RTL} Code Generation},
  author        = {Yang and Hu and Chen and Xia}, % TODO 补全作者名
  year          = {2026},
  eprint        = {2608.26588},
  archivePrefix = {arXiv}
}
@inproceedings{pearce2022asleep,
  title     = {Asleep at the Keyboard? Assessing the Security of {GitHub Copilot}'s Code Contributions},
  author    = {Pearce, Hammond and Ahmad, Baleegh and Tan, Benjamin and Dolan-Gavitt, Brendan and Karri, Ramesh},
  booktitle = {IEEE Symposium on Security and Privacy (S\&P)},
  year      = {2022},
  pages     = {}, % 未确认
  note      = {arXiv:2108.09293}
}
@inproceedings{vero2025baxbench,
  title     = {{BaxBench}: Can {LLMs} Generate Correct and Secure Backends?},
  author    = {Vero, Mark and M{\"u}ndler, Niels and Chibotaru, Victor and Raychev, Veselin and Baader, Maximilian and Jovanovi{\'c}, Nikola and He, Jingxuan and Vechev, Martin},
  booktitle = {International Conference on Machine Learning (ICML)},
  series    = {PMLR},
  volume    = {267},
  year      = {2025},
  note      = {arXiv:2502.11844}
}
@inproceedings{perry2023insecure,
  title     = {Do Users Write More Insecure Code with {AI} Assistants?},
  author    = {Perry, Neil and Srivastava, Megha and Kumar, Deepak and Boneh, Dan},
  booktitle = {ACM SIGSAC Conference on Computer and Communications Security (CCS)},
  year      = {2023},
  pages     = {}, % 未确认
  note      = {arXiv:2211.03622}
}
@article{yan2026guiding,
  title   = {Guiding {AI} to Fix Its Own Flaws: An Empirical Study on {LLM}-Driven Secure Code Generation},
  author  = {Yan and Vaidya and Zhang and Yao}, % TODO 补全作者名
  journal = {ACM Transactions on Software Engineering and Methodology},
  year    = {2026},
  note    = {arXiv:2506.23034}
}
@inproceedings{siddiq2026calibration,
  title     = {An Empirical Study of Security Calibration in Large Language Models for Code},
  author    = {Siddiq, Mohammed Latif and Rahman, Md. Nafiu and Santos, Joanna C. S.},
  booktitle = {IEEE International Conference on Software Maintenance and Evolution (ICSME)},
  year      = {2026},
  note      = {arXiv:2606.31159}
}
@misc{kozak2025debt,
  title         = {When Developer Aid Becomes Security Debt: A Systematic Analysis of Insecure Behaviors in {LLM} Coding Agents},
  author        = {Kozak and Zilouchian Moghaddam and Sivaraman}, % TODO 补全作者名
  year          = {2025},
  eprint        = {2507.09329},
  archivePrefix = {arXiv}
}
@misc{bhatt2023cyberseceval,
  title         = {Purple Llama {CyberSecEval}: A Secure Coding Benchmark for Language Models},
  author        = {Bhatt, Manish and Chennabasappa, Sahana and Nikolaidis, Cyrus and others},
  year          = {2023},
  eprint        = {2312.04724},
  archivePrefix = {arXiv}
}
@misc{ma2026risk,
  title         = {Poster: Rethinking Security in {LLM} Code Generation through Real-World Risk Scenarios},
  author        = {Ma, Lixun and Ma, Ruolong and Wang, Bei and Wei, Feng and Liu, Zhenguang and Cavallaro, Lorenzo and Chen, Wentao},
  year          = {2026},
  eprint        = {2607.23088},
  archivePrefix = {arXiv}
}
@misc{dhuri2026spec,
  title         = {Specification Before Generation: A Pre-Registered, Five-Model Paired Evaluation of a Specification Frame for {LLM}-Generated Code in Money, Time, Idempotency, and Access Tasks},
  author        = {Dhuri, Sandeep},
  year          = {2026},
  eprint        = {2609.23270},
  archivePrefix = {arXiv}
}
@misc{li2026usability,
  title         = {Usability as a Weapon: Attacking the Safety of {LLM}-Based Code Generation via Usability Requirements},
  author        = {Li, Yue and Li, Xiao and Wu, Hao and Zhang, Yue and Zhang, Yechao and Liu, Yating and Xu, Fengyuan and Zhong, Sheng},
  year          = {2026},
  eprint        = {2605.10133},
  archivePrefix = {arXiv}
}
@inproceedings{bosnak2025explicit,
  title     = {Explicit Vulnerability Generation with {LLMs}: An Investigation Beyond Adversarial Attacks},
  author    = {Bosnak, Emir and Moslemi, Sahand and Lami, Mayasah and Koyuncu, Anil},
  booktitle = {IEEE International Conference on Software Maintenance and Evolution (ICSME)},
  year      = {2025},
  note      = {arXiv:2507.10054}
}

% ===================== D. 名字与表面敏感性 =====================
@inproceedings{ullah2024secllmholmes,
  title     = {{LLMs} Cannot Reliably Identify and Reason About Security Vulnerabilities (Yet?): A Comprehensive Evaluation, Framework, and Benchmarks},
  author    = {Ullah, Saad and Han, Mingji and Pujar, Saurabh and Pearce, Hammond and Coskun, Ayse and Stringhini, Gianluca},
  booktitle = {IEEE Symposium on Security and Privacy (S\&P)},
  year      = {2024},
  pages     = {}, % 未确认
  note      = {arXiv:2312.12575}
}
@misc{yang2026anonvul,
  title         = {Discovery or Memorization? A Faithful Benchmark for Real-World Business-Logic Vulnerability Discovery},
  author        = {Yang, Rui and Xu, Yichao and Zhang, Zhuohao and Ji, Jiahao and Xiao, Chaowei and Cao, Yinzhi and Li, Ziyang},
  year          = {2026},
  eprint        = {2610.17542},
  archivePrefix = {arXiv}
}
@inproceedings{li2025svtrusteval,
  title     = {{SV-TrustEval-C}: Evaluating Structure and Semantic Reasoning in Large Language Models for Source Code Vulnerability Analysis},
  author    = {Li, Yansong and Branco, Paula and Hoole, Alexander M. and Marwah, Manish and Koduvely, Hari Manassery and Jourdan, Guy-Vincent and Jou, Stephan},
  booktitle = {IEEE Symposium on Security and Privacy (S\&P)},
  year      = {2025},
  pages     = {2791--2809},
  note      = {arXiv:2505.20630}
}
@misc{shahriar2026words,
  title         = {Words Speak Louder Than Code: Investigating Cognitive Heuristics in {LLM}-Based Code Vulnerability Detection},
  author        = {Shahriar, Asif and Cai, Hongyu and Benkraouda, Hadjer and Wang, Gang and Celik, Z. Berkay},
  year          = {2026},
  eprint        = {2606.30587},
  archivePrefix = {arXiv},
  note          = {Accepted at IEEE S\&P 2027}
}
@inproceedings{bernstein2026fpa,
  title     = {Trust Me, {I} Know This Function: Hijacking {LLM} Static Analysis using Bias},
  author    = {Bernstein, Shir and Beste, David and Ayzenshteyn, Daniel and Sch{\"o}nherr, Lea and Mirsky, Yisroel},
  booktitle = {Network and Distributed System Security Symposium (NDSS)},
  year      = {2026},
  note      = {arXiv:2508.17361}
}
@misc{le2025names,
  title         = {When Names Disappear: Revealing What {LLMs} Actually Understand About Code},
  author        = {Le, Cuong Chi and Pham, Minh V. T. and Van, Cuong Duc and Phan, Hoang N. and Phan, Huy N. and Nguyen, Tien N.},
  year          = {2025},
  eprint        = {2510.03178},
  archivePrefix = {arXiv}
}
@inproceedings{lam2025codecrash,
  title     = {{CodeCrash}: Exposing {LLM} Fragility to Misleading Natural Language in Code Reasoning},
  author    = {Lam and Wang and Huang and Lyu}, % TODO 补全作者名
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  year      = {2025},
  note      = {arXiv:2504.14119}
}
@misc{sun2026evasion,
  title         = {Syntax- and Compilation-Preserving Evasion of {LLM} Vulnerability Detectors},
  author        = {Sun and Oprea and Wong}, % TODO 补全作者名
  year          = {2026},
  eprint        = {2602.00305},
  archivePrefix = {arXiv}
}
@misc{zhu2026natural,
  title         = {Natural Code Transformation Confuses Agents in Vulnerability Analysis},
  author        = {Zhu and Bhaskar and Zheng and Zhao and Pei}, % TODO 补全作者名
  year          = {2026},
  eprint        = {2610.14350},
  archivePrefix = {arXiv}
}

% ===================== E. 结构同构与类比 =====================
@inproceedings{mirzadeh2025gsmsymbolic,
  title     = {{GSM-Symbolic}: Understanding the Limitations of Mathematical Reasoning in Large Language Models},
  author    = {Mirzadeh, Iman and Alizadeh, Keivan and Shahrokhi, Hooman and Tuzel, Oncel and Bengio, Samy and Farajtabar, Mehrdad},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2025},
  note      = {arXiv:2410.05229}
}
@inproceedings{wu2024reasoning,
  title     = {Reasoning or Reciting? Exploring the Capabilities and Limitations of Language Models Through Counterfactual Tasks},
  author    = {Wu, Zhaofeng and Qiu, Linlu and Ross, Alexis and Aky{\"u}rek, Ekin and Chen, Boyuan and Wang, Bailin and Kim, Najoung and Andreas, Jacob and Kim, Yoon},
  booktitle = {Proceedings of the 2024 Conference of the North American Chapter of the Association for Computational Linguistics (Volume 1: Long Papers)},
  year      = {2024},
  pages     = {1819--1862},
  url       = {https://aclanthology.org/2024.naacl-long.102/}
}
@misc{valmeekam2024o1,
  title         = {{LLMs} Still Can't Plan; Can {LRMs}? A Preliminary Evaluation of {OpenAI}'s o1 on {PlanBench}},
  author        = {Valmeekam, Karthik and Stechly, Kaya and Kambhampati, Subbarao},
  year          = {2024},
  eprint        = {2409.13373},
  archivePrefix = {arXiv}
}
@inproceedings{valmeekam2023planbench,
  title     = {{PlanBench}: An Extensible Benchmark for Evaluating Large Language Models on Planning and Reasoning about Change},
  author    = {Valmeekam, Karthik and Marquez, Matthew and Olmo, Alberto and Sreedharan, Sarath and Kambhampati, Subbarao},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS), Datasets and Benchmarks Track},
  year      = {2023}
}
@article{dasgupta2024content,
  title   = {Language Models, Like Humans, Show Content Effects on Reasoning Tasks},
  author  = {Dasgupta, Ishita and Lampinen, Andrew K. and Chan, Stephanie C. Y. and Sheahan, Hannah R. and Creswell, Antonia and Kumaran, Dharshan and McClelland, James L. and Hill, Felix},
  journal = {PNAS Nexus},
  year    = {2024},
  volume  = {}, % 未确认
  number  = {}, % 未确认
  note    = {arXiv:2207.07051}
}
@article{sourati2024arn,
  title   = {{ARN}: Analogical Reasoning on Narratives},
  author  = {Sourati, Zhivar and Ilievski, Filip and Sommerauer, Pia and Jiang, Yifan},
  journal = {Transactions of the Association for Computational Linguistics},
  year    = {2024},
  volume  = {12},
  pages   = {}, % 未确认
  url     = {https://aclanthology.org/2024.tacl-1.59/}
}
@article{lewis2025analogy,
  title   = {Evaluating the Robustness of Analogical Reasoning in Large Language Models},
  author  = {Lewis, Martha and Mitchell, Melanie},
  journal = {Transactions on Machine Learning Research},
  year    = {2025},
  note    = {arXiv:2411.14215；TMLR 据 UvA 仓库记录}
}
@inproceedings{jiang2024tokenbias,
  title     = {A Peek into Token Bias: Large Language Models Are Not Yet Genuine Reasoners},
  author    = {Jiang, Bowen and Xie, Yangxinyu and Hao, Zhuoqun and Wang, Xiaomeng and Mallick, Tanwi and Su, Weijie J. and Taylor, Camillo J. and Roth, Dan},
  booktitle = {Proceedings of EMNLP 2024},
  year      = {2024},
  pages     = {}, % 未确认
  url       = {https://aclanthology.org/2024.emnlp-main.272/}
}
@inproceedings{hua2025contexthub,
  title     = {Disentangling Logic: The Role of Context in Large Language Model Reasoning Capabilities},
  author    = {Hua and Zhu and Li and Fan and Jin and Lin and Xue and Li and Wang and Zhang}, % TODO 补全作者名
  booktitle = {Findings of the Association for Computational Linguistics: ACL 2025},
  year      = {2025},
  url       = {https://aclanthology.org/2025.findings-acl.983/}
}
@inproceedings{wang2026story,
  title     = {The Story Shapes the Agent: Narrative Priors in {LLM} Behavior},
  author    = {Wang and Lester and Srivastava}, % TODO 补全作者名
  booktitle = {Conference on Language Modeling (COLM)},
  year      = {2026},
  note      = {arXiv:2607.18566}
}
@misc{abdaljalil2026isosci,
  title         = {{IsoSci}: A Benchmark of Isomorphic Cross-Domain Science Problems for Evaluating Reasoning versus Knowledge Retrieval in {LLMs}},
  author        = {Abdaljalil and Serpedin and Kurban}, % TODO 补全作者名
  year          = {2026},
  eprint        = {2607.01431},
  archivePrefix = {arXiv}
}
@misc{mukhopadhyay2025phantom,
  title         = {{PHANTOM RECALL}: When Familiar Puzzles Fool Smart Models},
  author        = {Mukhopadhyay and others}, % TODO 补全作者名
  year          = {2025},
  eprint        = {2510.11812},
  archivePrefix = {arXiv}
}
@inproceedings{yan2025ror,
  title     = {Recitation over Reasoning: How Cutting-Edge Language Models Can Fail on Elementary School-Level Reasoning Problems?},
  author    = {Yan and Xu and Du and Yao and Wang and Guo and Chen}, % TODO 补全作者名
  booktitle = {Proceedings of AACL-IJCNLP 2025},
  year      = {2025},
  note      = {arXiv:2504.00509}
}
@article{gick1980analogical,
  title   = {Analogical Problem Solving},
  author  = {Gick, Mary L. and Holyoak, Keith J.},
  journal = {Cognitive Psychology},
  year    = {1980},
  volume  = {12},
  number  = {3},
  pages   = {306--355},
  doi     = {10.1016/0010-0285(80)90013-4}
}
@inproceedings{fu2024isobench,
  title     = {{IsoBench}: Benchmarking Multimodal Foundation Models on Isomorphic Representations},
  author    = {Fu, Deqing and Guo, Ruohao and Khalighinejad, Ghazal and Liu, Ollie and Dhingra, Bhuwan and Yogatama, Dani and Jia, Robin and Neiswanger, Willie},
  booktitle = {Conference on Language Modeling (COLM)},
  year      = {2024},
  note      = {arXiv:2404.01266}
}
@misc{puranam2025analogical,
  title         = {Can {LLMs} Help Improve Analogical Reasoning For Strategic Decisions? Experimental Evidence from Humans and {GPT-4}},
  author        = {Puranam, Phanish and Sen, Prothit and Workiewicz, Maciej},
  year          = {2025},
  eprint        = {2505.00603},
  archivePrefix = {arXiv}
}
@inproceedings{ye2024analobench,
  title     = {{AnaloBench}: Benchmarking the Identification of Abstract and Long-context Analogies},
  author    = {Ye, Xiao and Wang, Andrew and Choi, Jacob and Lu, Yining and Sharma, Shreya and Shen, Lingfeng and Tiyyala, Vijay Murari and Andrews, Nicholas and Khashabi, Daniel},
  booktitle = {Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing},
  year      = {2024},
  pages     = {13060--13082},
  url       = {https://aclanthology.org/2024.emnlp-main.725}
}

% ===================== F. 协议状态机、安全协议、业务逻辑 =====================
@inproceedings{chen2026rfcllm,
  title     = {{RFCLLM}: Evaluating {LLMs}' Reasoning Ability of Network Protocol State Machines},
  author    = {Chen, Anqi and Goldwasser, Dan and Nita-Rotaru, Cristina},
  booktitle = {Findings of the Association for Computational Linguistics: EMNLP 2026},
  year      = {2026},
  pages     = {46227--46246},
  url       = {https://aclanthology.org/2026.findings-emnlp.2161/},
  note      = {arXiv:2609.13389}
}
@inproceedings{shen2025psmbench,
  title     = {{PSMBench}: A Benchmark and Dataset for Evaluating {LLMs} Extraction of Protocol State Machines from {RFC} Specifications},
  author    = {Shen, Zilin and Luo, Xinyu and Karim, Imtiaz and Bertino, Elisa},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS), Datasets and Benchmarks Track},
  year      = {2025}
}
@inproceedings{pacheco2022attack,
  title     = {Automated Attack Synthesis by Extracting Finite State Machines from Protocol Specification Documents},
  author    = {Pacheco, Maria Leonor and von Hippel, Max and Weintraub, Ben and Goldwasser, Dan and Nita-Rotaru, Cristina},
  booktitle = {IEEE Symposium on Security and Privacy (S\&P)},
  year      = {2022},
  pages     = {}, % 未确认
  note      = {arXiv:2202.09470}
}
@article{modesti2026symbolic,
  title   = {Evaluating Large Language Models for Symbolic Security Protocol Analysis},
  author  = {Modesti, Paolo and Ahmed, Syed and Sfyrakis, Ioannis and Enodolomwanyi, Derek},
  journal = {Electronics},
  year    = {2026},
  volume  = {15},
  number  = {18},
  pages   = {4141},
  note    = {arXiv:2607.20712}
}
@misc{curaba2024cryptoformaleval,
  title         = {{CryptoFormalEval}: Integrating {LLMs} and Formal Verification for Automated Cryptographic Protocol Vulnerability Detection},
  author        = {Curaba, Cristian and D'Ambrosi, Denis and Minisini, Alessandro and P{\'e}rez-Campanero Antol{\'i}n, Natalia},
  year          = {2024},
  eprint        = {2411.13627},
  archivePrefix = {arXiv},
  note          = {NeurIPS 2024 workshop}
}
@inproceedings{mao2025modeling,
  title     = {{LLM}-aided Automatic Modeling for Security Protocol Verification},
  author    = {Mao, Ziyu and Wang, Jingyi and Sun, Jun and Qin, Shengchao and Xiong, Jiawen},
  booktitle = {Proceedings of the IEEE/ACM International Conference on Software Engineering (ICSE)},
  year      = {2025}
}
@misc{fang2026llverifier,
  title         = {Towards Tackling Application Logic Flaws through Autonomous Formal-Logic Modeling and Automated Reasoning},
  author        = {Fang, Yiwei and Liu, Yichen and Xing, Luyi},
  year          = {2026},
  eprint        = {2609.10537},
  archivePrefix = {arXiv}
}
@misc{huang2026secgoal,
  title         = {{SecGoal}: A Benchmark for Extracting Formalizable Security Goals from Protocol Documents},
  author        = {Huang, Dawei and Li, Hui and Jia, Bo and Feng, Haonan and Guan, Jingjing and Jiao, Yueshuang and Li, Xiangdong},
  year          = {2026},
  eprint        = {2604.27601},
  archivePrefix = {arXiv}
}
@misc{zheng2025rfcaudit,
  title         = {{RFCAudit}: An {LLM} Agent for Functional Bug Detection in Network Protocols},
  author        = {Zheng, Mingwei and Wang, Chengpeng and Liu, Xuwei and Guo, Jinyao and Feng, Shiwei and Zhang, Xiangyu},
  year          = {2025},
  eprint        = {2506.00714},
  archivePrefix = {arXiv}
}
@inproceedings{meng2024chatafl,
  title     = {Large Language Model guided Protocol Fuzzing},
  author    = {Meng, Ruijie and Mirchev, Martin and B{\"o}hme, Marcel and Roychoudhury, Abhik},
  booktitle = {Network and Distributed System Security Symposium (NDSS)},
  year      = {2024}
}
@inproceedings{sun2024gptscan,
  title     = {{GPTScan}: Detecting Logic Vulnerabilities in Smart Contracts by Combining {GPT} with Program Analysis},
  author    = {Sun, Yuqiang and Wu, Daoyuan and Xue, Yue and Liu, Han and Wang, Haijun and Xu, Zhengzi and Xie, Xiaofei and Liu, Yang},
  booktitle = {Proceedings of the IEEE/ACM International Conference on Software Engineering (ICSE)},
  year      = {2024},
  note      = {arXiv:2308.03314}
}
@misc{reinpold2024spec,
  title         = {Exploring {LLMs} for Verifying Technical System Specifications Against Requirements},
  author        = {Reinpold, Lasse M. and Schieseck, Marvin and Wagner, Lukas P. and Gehlhoff, Felix and Fay, Alexander},
  year          = {2024},
  eprint        = {2411.11582},
  archivePrefix = {arXiv}
}
@misc{samiei2025illusion,
  title         = {The Illusion of Procedural Reasoning: Measuring Long-Horizon {FSM} Execution in {LLMs}},
  author        = {Samiei, Mahdi and Mansouri, Mahdi and Soleymani Baghshah, Mahdieh},
  year          = {2025},
  eprint        = {2511.14777},
  archivePrefix = {arXiv}
}
@inproceedings{aygun2025laprad,
  title     = {{LAPRAD}: {LLM}-Assisted {PRotocol} Attack Discovery},
  author    = {Aygun, R. Can and Afek, Yehuda and Bremler-Barr, Anat and Kleinrock, Leonard},
  booktitle = {IFIP Networking Conference},
  year      = {2025},
  note      = {arXiv:2510.19264}
}
@inproceedings{guan2025dabl,
  title     = {{DABL}: Detecting Semantic Anomalies in Business Processes Using Large Language Models},
  author    = {Guan, Wei and Cao, Jian and Gao, Jianqi and Zhao, Haiyan and Qian, Shiyou},
  booktitle = {Proceedings of the AAAI Conference on Artificial Intelligence},
  year      = {2025},
  note      = {arXiv:2406.15781}
}
@misc{munshi2025acseeval,
  title         = {{ACSE-Eval}: Can {LLMs} threat model real-world cloud infrastructure?},
  author        = {Munshi, Sarthak and Pathak, Swapnil and Ghatode, Sonam and Priyadarshini, Thenuga and Chandramouleeswaran, Dhivya and Rana, Ashutosh},
  year          = {2025},
  eprint        = {2505.11565},
  archivePrefix = {arXiv}
}
```
