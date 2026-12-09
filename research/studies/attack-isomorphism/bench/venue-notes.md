# 投稿要点：ACL 2027（经 ARR）与备选 ICML 2027

查阅日期：2026-12-01。只用官方页面：2027.aclweb.org、aclrollingreview.org、github.com/acl-org、aclweb.org adminwiki、icml.cc。
标 **【未确认】** 的内容，表示官方页面目前没有写，或写得不完整。

---

## 1. ARR 周期与截止时间

| 事项 | 内容 | 来源 |
|---|---|---|
| 对应周期 | **ARR 2027 年 1 月周期**。ACL 2027 主会征稿页写的是“ARR 2027 January cycle” | https://2027.aclweb.org/calls/main/ |
| 投稿截止 | **2027-01-04 23:59，UTC-12（AoE）**，长文和短文相同。换算后是北京时间 **2027-01-05 19:59** | https://2027.aclweb.org/ ；https://2027.aclweb.org/calls/main/ |
| 时区原文 | “All deadlines are 11:59PM UTC-12:00 (“anywhere on Earth”).” | https://2027.aclweb.org/calls/main/ |
| ARR 日期页 | ACL 2027 一行只写“January, 2027”，没有具体日期，承诺截止一栏为空。审稿日程表只排到 2026 年 10 月周期，**没有 1 月周期的审稿、作者回复和 meta-review 日期**【未确认】 | https://aclrollingreview.org/dates |
| 承诺（commitment）截止 | 主页写 **TBA**，征稿页写承诺链接“not available yet”【未确认】 | https://2027.aclweb.org/ |
| 可承诺的稿件 | 来自 ARR 2027 年 1 月周期或更早周期、已有审稿和 meta-review 的稿件都可以承诺。承诺时不能增删作者 | https://2027.aclweb.org/calls/main/ |
| 会议 | 2027-08-17 至 08-22，日本京都。主会 08-20 至 08-22。录用通知和 camera-ready 日期都是 TBA | https://2027.aclweb.org/ |
| 投稿系统 | OpenReview。投稿站点通常在截止前约两周开放 | https://aclrollingreview.org/cfp ；https://aclrollingreview.org/sustainable-reviewing-2026 |
| Findings | 没进主会的稿件会自动考虑收入 Findings of ACL | https://2027.aclweb.org/calls/main/ |

**截止后还有几项期限**（相对 1 月 4 日 AoE，具体日期由本组推算）：
- 服务贡献者（service contributor）须在截止后 **48 小时内**填完登记表，即约 2027-01-06 AoE。
- 所有作者须在截止后 **1 周内**完成 OpenReview 个人资料（含 ORCID），即约 2027-01-11 AoE。
- 来源：https://aclrollingreview.org/cfp ；https://aclrollingreview.org/sustainable-reviewing-2026

## 2. 篇幅限制

- **长文 8 页，短文 4 页**，只算正文内容。录用后的终版各多 1 页，即长文 9 页、短文 5 页。
  - 来源：https://aclrollingreview.org/cfp ；https://2027.aclweb.org/calls/main/ ；https://acl-org.github.io/ACLPUB/formatting.html
- **以下内容不计入页数**：Limitations、Ethical Considerations（可选）、References（不限页数）、Acknowledgments（仅终版）、附录和补充材料。
  - 来源：https://aclrollingreview.org/cfp ；https://acl-org.github.io/ACLPUB/formatting.html
- **章节顺序**：Conclusion → Limitations（必需）→ Ethical Considerations（可选）→ Acknowledgments（仅终版）→ References → Appendices。
  - 来源：https://acl-org.github.io/ACLPUB/formatting.html
- **以下情况会被直接拒稿（desk reject）**：
  - 超页；
  - 压缩竖向间距；
  - 把结果塞进 Limitations；
  - 把评审判断所需的关键内容放进附录，被视为规避页数。
  - 来源：https://aclrollingreview.org/cfp
- **附录排版**：必须双栏。只有以证明、推导为主的数学内容可以单栏。格式页**没有**给代码或 prompt 单栏的例外，代码和数据应作为补充材料单独上传。这一点影响我们放 prompt 和规则清单的附录。
  - 来源：https://acl-org.github.io/ACLPUB/formatting.html ；https://aclrollingreview.org/cfp
- **纸张和字体**：只能用 A4。字体为 Times 或 Computer Modern，正文 11pt，所有字体必须嵌入 PDF。
  - 来源：https://acl-org.github.io/ACLPUB/formatting.html

## 3. 模板

- **官方模板**：https://github.com/acl-org/acl-style-files
  - 包含 `acl_latex.tex`（pdfLaTeX）、`acl_lualatex.tex`（XeLaTeX/LuaLaTeX）、`acl.sty`、`acl_natbib.bst` 和 `custom.bib`。
  - README 原文：“Authors may not modify these style files or use templates designed for other conferences.”
- **Overleaf 模板**：https://www.overleaf.com/latex/templates/association-for-computational-linguistics-acl-conference/jvxskxpnznfj （链接取自上面仓库的 README）
- **送审版必须打开 `[review]` 选项**。
  - 来源：https://aclrollingreview.org/authorchecklist
- **格式说明**：https://acl-org.github.io/ACLPUB/formatting.html
  - 不按模板排版的稿件“will be rejected without review”（来源：https://aclrollingreview.org/cfp）。
- **README 没写的内容**：Word 模板、更新日期，以及是否专为 ACL 2027 更新【未确认】。

## 4. Limitations 章节（强制）

- 原文：“Authors are required to discuss the limitations of their work in a dedicated section titled "Limitations".”
- 位置在正文之后、参考文献之前，不计页数。
- **没有 Limitations 章节的稿件会被直接拒稿。**
- 这一节只能讨论局限，不得加入新方法、新分析、新实验或新图表。
- 来源：https://aclrollingreview.org/cfp#limitations ；https://aclrollingreview.org/authorchecklist

## 5. Responsible NLP Research Checklist

- 在 OpenReview 投稿表单里填写，不再单独附 PDF（2024 年 2 月之前要附 PDF）。
- 有系统性缺漏、敷衍全填 yes、该写章节号或理由却没写的，会被直接拒稿。答“No”本身不会导致拒稿，但要写理由。
- 来源：https://aclrollingreview.org/responsibleNLPresearch ；https://aclrollingreview.org/authorchecklist

各节和本文的关系：

- **A 节（所有稿件）**：A1 Limitations；A2 潜在风险，包括滥用、安全和双重用途。本文基于攻击原型，A2 要认真写。
- **B 节（科学制品，artifacts）**：B1 引用制品的作者；B2 许可证；B3 预期用途是否一致，以及自建制品的预期用途；B4 个人信息和冒犯性内容；B5 文档，包括领域、语言等；B6 统计信息，如样本数和划分。**我们发布基准，B 节全部适用。**
- **C 节（计算实验）**：C1 参数量、计算预算和基础设施；C2 实验设置和超参数；C3 误差条，以及结果是单次运行还是平均；C4 所用软件包和设置。闭源模型参数量未知时，要写理由。
- **D 节（人工标注者）**：只有用到人工标注才需要填。
- **E 节（AI 助手）**：E1 披露写作或编码中使用的 AI 助手。
- **是否随录用论文公开**：
  - 2023 年 ACL 政策博文说，清单答案会作为附录随录用论文公开（https://2023.aclweb.org/blog/ACL-2023-policy/）。
  - 当前的 ARR 清单页没有说是否公开【未确认现行做法】。

## 6. 匿名与预印本

- **双向匿名**：
  - 不写作者和单位，自引用第三人称，例如写“Smith previously showed”。
  - 补充材料和代码链接也要匿名，建议用 https://anonymous.4open.science/ 。
  - **不得用 Dropbox、Google Drive 等能追踪下载的链接。**
  - 送审版的 Acknowledgements 里只能放生成式 AI 使用的披露。
  - 来源：https://aclrollingreview.org/cfp ；https://aclrollingreview.org/authorchecklist
- **预印本**：
  - 自 2024-02-15 起取消匿名期，审稿期间可以发布和讨论非匿名预印本。
  - ACL 仍通过论文奖项和边缘稿件的录用优先权鼓励保持匿名。
  - 投稿表单里要填“preprint status”。如果选了“we do not intend to release”这类不发布选项，它具有约束力：meta-review 发布前不得挂预印本，违反会被直接拒稿。
  - 来源：https://aclrollingreview.org/cfp ；https://www.aclweb.org/adminwiki/images/5/56/ACL_Anonymity_Policy.pdf ；https://aclrollingreview.org/authorchecklist

## 7. 作者的审稿义务（2026 年 10 月起的 sustainable reviewing 政策）

- **服务贡献者**：每篇稿件须指定一名**合格的服务贡献者**（reviewer 或 chair）。此人要为稿件质量担保，并承担审稿任务。
  - 每提名 1 篇稿件，此人须审 **5 篇稿件**，或做 8 篇 meta-review。
  - 一人每个周期最多为 **2 篇**稿件担任贡献者，对应最多审 10 篇或做 16 篇 meta-review。
  - 没有合格作者时，可以指定一名非作者的合格者。
  - 来源：https://aclrollingreview.org/sustainable-reviewing-2026 ；https://aclrollingreview.org/cfp
- **没有服务贡献者的稿件**：进入抽签，争取剩余审稿容量。**没抽中就直接拒稿。** 重投的稿件也同样要有贡献者，否则也进抽签。
  - 来源同上。
- **合格标准**：
  - 有博士学位，或是博后、教职：在主要 CL 会议、Findings 或其他主要相关会议上 **≥2 篇**论文。
  - 博士生，或有硕士学位的业界研究者：**≥3 篇**论文。不算 workshop，**不看作者排序**。
  - 本科生和硕士生不能走发表论文这条路，只能在合格主审带领下做二审（secondary reviewer）。积累 10 篇二审后，可以申请人工认证。
  - 来源：https://aclrollingreview.org/qualifications
  - **⚠ 待本组核实：作者中谁符合资格。这直接决定稿件能否保证进入审稿。**
- **期限与违规后果**：
  - 贡献者须在截止后 48 小时内填完登记表，否则稿件进入抽签。
  - 贡献者遇到紧急情况，须及时申报并提供替补，否则其担保和合著的所有稿件都会被直接拒稿。
  - 来源：https://aclrollingreview.org/sustainable-reviewing-2026 ；https://aclrollingreview.org/authorchecklist
- **个人资料**：所有作者都要有完整的 OpenReview 资料，含 ORCID、单位、教育经历，有 DBLP 或 ACL Anthology 链接的也要填。不再允许只用邮箱登记合著者。违反会被直接拒稿。
  - 来源：https://aclrollingreview.org/cfp ；https://aclrollingreview.org/authorchecklist
- **投稿上限**：每位作者每个周期最多 20 篇，其中第一作者或共同第一作者最多 5 篇。
  - 来源：https://aclrollingreview.org/sustainable-reviewing-2026
- **未确认事项**：政策公告（2026-09-11）只写“从 2026 年 10 月起适用”，没有单独提到 2027 年 1 月周期。按字面理解，1 月周期同样适用【推断】。

## 8. LLM 使用规则

- **作者资格与披露**：生成式 AI 不能作为作者。写作或编码中的使用要在清单 E1 和 Acknowledgements 里披露，编码的使用还要在代码 README 里披露。
  - 来源：https://aclrollingreview.org/cfp ；https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics
- **ACL 的六类辅助**：
  - (a) 纯语言润色：无需披露。
  - (b) 短输入补全：无需披露。
  - (c) 文献检索：照常要求引用准确。
  - (d) 低新颖性文本：须披露并核对准确性。
  - (e) 由模型提出新想法：须披露。
  - (f) 新想法加新文字：不允许，模型不能算合著者。
  - 列表以外的用法视为不当。所有作者对正确性负责，并须检查抄袭。
  - 来源：https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics#Guidelines_for_Generative_Assistance_in_Authorship ；ACL 2027 征稿页引用的 https://2023.aclweb.org/blog/ACL-2023-policy/
- **Prompt injection 禁令**：试图通过 prompt injection 等方式操纵机器“读者”的稿件可能被直接拒稿。正文只能写给人类读者。本文附录里会有给模型的 prompt，要放在明确标注的示例里，避免被误判。
  - 来源：https://aclrollingreview.org/cfp ；https://aclrollingreview.org/authorchecklist
- **引用核查**：编造的引用、标识符指向错误论文、作者列表严重错误，以及引文不支持论点，严重的可以被直接拒稿。作者须在投稿前自行核查参考文献。
  - 来源：https://aclrollingreview.org/references
- **文本重用**：与其他已投或已发表作品的重合不得超过 10%（按 token 计）。作者自己的预印本不计入。
  - 来源：https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics#Text_Re-use

## 9. 数据集和基准的要求

- **没有单独的数据集或基准赛道**，也没有专门规则【官方页面未见】。
- 投稿时可以选“Data resources”“Publicly available software and/or pre-trained models”等贡献类型（来源：https://aclrollingreview.org/cfp）。
- **研究领域**：ARR 有 **Resources and Evaluation** 领域，涵盖 benchmarking、评测方法和统计检验。
  - Interpretability and Analysis、NLP and Code Models、Language Modeling（关键词含 safety、security、adversarial attacks）也都相关。
  - 注意：ACL 2027 征稿页列出的主题里**没有**“Resources and Evaluation”，ARR 领域页有。以 OpenReview 表单的实际选项为准【未确认】。
  - 来源：https://aclrollingreview.org/areas ；https://2027.aclweb.org/calls/main/
- **补充材料**：
  - 数据打成一个 .tgz 或 .zip，与软件分开，完全匿名。
  - 审稿人不必看附录，所以读者应该只读正文就能理解。
  - 鼓励附 data sheet 和 model card。
  - 来源：https://aclrollingreview.org/cfp ；https://aclrollingreview.org/authorchecklist
- **协调披露（与本文相关）**：
  - 描述让模型产生有害行为的**新的、未发表的对抗技术**的论文，须先通知开发方，至少 30 天后才能首次公开，并记录披露过程。
  - 不经对抗技术、“开箱即有”的问题不算漏洞。
  - 本文用的是公开的经典攻击，测的是模型的默认行为，按字面看**不在范围内**【本组解读，非官方结论】。
  - 来源：https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics#Co-ordinated_disclosure
- **有害内容**：只有在相关、必要、事先加警示且合法时才能纳入。
  - 来源：同上伦理政策页

## 10. 重投（resubmission）规则

- **新稿与重投的区分**：只有题目完全不同才算新稿。改进方法、扩展实验都算重投。
- **重投须提供的材料**：上一版的链接、修改概述，以及对每条 weakness 的逐条回应。没有声明上一版的，即使上一版被直接拒稿，也会被直接拒稿。修改概述 PDF 里不要写会暴露身份的信息。
- **按上一版 meta-review 分数的限制**：
  - 1.5 分：须跳过一个周期才能重投。
  - 1 分：不得重投。
- **审稿人与作者变更**：
  - 重投默认回到原审稿人和原 AC，申请更换须说明理由。
  - 作者可以加人，但须说明理由；原则上不得删人。
- **撤稿**：截止后超过 48 小时撤稿，要等到第二个后续周期才能再投。收到第一份审稿意见后，不能撤稿后当新稿重投。
- **一稿多投**：ARR 审稿期间不得在其他会议或期刊（含 ICML）审稿。同一时间只能有一份副本在 ARR。
- 来源：https://aclrollingreview.org/cfp#resubmission-policy ；https://aclrollingreview.org/cfp#withdrawal-policy ；https://aclrollingreview.org/cfp#multiple-submission-policy ；https://aclrollingreview.org/authorchecklist

## 11. 备选：ICML 2027

| 事项 | 内容 | 来源 |
|---|---|---|
| 摘要截止 | **2027-01-14 23:59 AoE** | https://icml.cc/Conferences/2027/Dates ；https://icml.cc/Conferences/2027/CallForPapers |
| 全文截止 | **2027-01-22 23:59 AoE**，不延期 | 同上 |
| 会议 | 2027-07-31 至 08-06，巴西里约热内卢，线下 | https://icml.cc/Conferences/2027/CallForPapers |
| 篇幅 | 正文 8 页。参考文献、影响声明和附录不限页数 | 同上 |
| 必需声明 | Impact Statement（放在文末，不计页数）；AI Disclosure Statement（实质性使用生成式 AI 时必需，不计页数） | 同上 |
| 审稿义务 | 每篇指定一名作者做 reciprocal reviewer，每人最多为 6 篇担任。作者有 ≥3 篇投稿的须进入程序委员会。每人最多 20 篇。不符合要求的直接拒稿 | 同上 |
| 预印本 | 允许挂 arXiv，但送审版不得引用非匿名版本，也不得宣传为 ICML 投稿 | 同上 |

**ARR 与 ICML 不能并行投稿（本组根据两方规则推断）**：

- ARR 禁止审稿期间在 ICML 等会议同时审稿，ICML 也禁止并行投稿。ICML 截止（1 月 14 日 / 22 日）落在 ARR 1 月周期的审稿期内。
- 因此同一篇稿子不能两边都投。要转投 ICML，就得在投 ICML 之前从 ARR 撤稿。截止后超过 48 小时撤稿，下一个 ARR 周期也不能再投。
- 所以 ICML 只能作为**“1 月 4 日前没准备好 ARR”时的替代路线**，不能当作 ARR 失败后的保底。

## 12. 待核实事项

1. ACL 2027 的承诺截止日期，以及 ARR 1 月周期的审稿、作者回复和 meta-review 日期。官方页面目前写 TBA 或为空。
2. 作者中谁是合格的服务贡献者（见第 7 节）。如果没人合格，要找非作者的合格者担保，否则只能参加抽签。
3. 所有作者都要准备好 OpenReview 资料（含 ORCID）。
4. 放 prompt 和规则清单的附录必须双栏。如果放不下，就作为匿名补充材料上传。
