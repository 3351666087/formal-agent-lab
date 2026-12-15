<!-- 自建扩展阶段（非下发任务书），由用户反馈驱动：安全/攻击领域必须是真实攻击模型，不要玩具、不要“已攻陷/已加固”的可达性抽象，要进攻也要防御，并基于一个著名大型 GitHub 项目的真实重大漏洞（修复前/后版本）建立攻击/防御形式化模型。复选框 P8-01 / P8-02，scripts/tick.py 记录。开发模型 Claude Opus 4.8，trailer 见提交。 -->

# Phase 8：真实攻击模型（含真实 CVE）与验证器判定的实验

把安全领域重做为**真实攻击模型**：状态是真实安全态势（立足点、管理员、窃取的凭据、网络可达、数据外泄），动作是带前置条件/效果的攻击技术，防御是门控技术的常量，攻击者的目标由 Z3 规划达成——不是 `compromised[step]`/`hardened[step]` 的可达性抽象。进攻与防御并重，并基于真实 CVE 建模。

## 8.1 · 真实攻击模型与验证器判定研究

- [ ] **P8-01** 构建真实攻击模型（企业攻击模型 + Log4Shell CVE 模型），以 Z3 为基准答案，接入研究评分与数据隔离。

- 企业攻击模型 `packages/domain-mal/attack_model.py`：`enterprise_attack_model(scale, defenses)`，scale 3 时 32 状态变量 / 33 攻击技术，两条通往 DB-admin 凭据的独立路径使最小防御集非平凡；经 Z3 规划到 `data_exfiltrated`。
- 真实 CVE `packages/domain-mal/cve_2021_44228.py`：Log4Shell（CVE-2021-44228，Apache Log4j 2，github.com/apache/logging-log4j2）。易受攻击 2.14.1 可达 RCE，修复版 2.15/2.16/2.17 被阻断；6 步攻击链为顺序链，六个单一控制各自即可切断（纵深防御）。`test_cve_log4shell.py` 11 项断言。
- 研究体 `research/studies/cyber-attackmodel`（四类题：最短攻击链/部署防御后可达性/最小防御数/技术可用性）；评分器 `attackgraph.analysis@1`；检查 `scripts/cyber_attackmodel_check.py`（组 `p8`）。答案以 `{"value":…}` 包裹防泄漏。

## 8.2 · 真实双模型批次与平台可视化

- [ ] **P8-02** 在授权额度内对真实攻击模型运行双模型批次；把真实攻击模型（企业 + Log4Shell 修复前/后）落到安全项目（模型工作台/场景/实验/证据），不留任何非攻击模型。

- 批次：`fal research study run research/studies/cyber-attackmodel`（576 单元，gpt-6-astra + claude-opus-5-5，可续跑）。
- 平台：`scripts/seed_security_enterprise.py`（企业攻击模型 + 红队场景 + 运行）、`scripts/seed_cve_log4shell.py`（Log4Shell 易受攻击 2.14.1 运行 SUCCEEDED → RCE；已修复 2.16.0 运行 BUDGET_EXHAUSTED → 修复成立）。安全项目 `攻击模型安全分析（防御）`。
- 清理：删除攻击“图”抽象（analysis.py、cyber-attackgraph/cyber-enterprise 研究体与结果、相关脚本），平台与仓库均只保留真实攻击模型。

## 8.3 · 服务器真实复现 + 词汇中性化对照研究（cyber-rename）

- [ ] **P8-03** 在授权集群 `fal-vuln-lab` 隔离区真实执行两条攻击链并留证；把同一形式结构改名成中性词汇后跑 claude-opus-5-5（官方直连）对照研究，在平台上记录。

- 服务器复现（XJTLU-IoT · 命名空间 `fal-vuln-lab`，仅限该区）：Log4Shell 6 步链全通（LDAP 引用 → 远程类加载 → root RCE，证据 `deploy/vuln-lab/evidence/01~03`）；Struts S2-045 无认证 RCE → recon → creds → 横向 → 读假库 → 外泄至攻击者（证据 `evidence/10~14`）；复现手册 `deploy/vuln-lab/RUNBOOK.md`（含利用代码，**不入库**）。
- 对照研究 `research/studies/cyber-rename`（构建器 `scripts/cyber_rename_study.py`）：两个 CVE 模型 × 四套词汇（原词汇 attackmodel / 中性物流 logistics / 语义空对照 abstract：s1..s6、operator、toggle / anchored：与 abstract 字节一致、仅多贴一段“防御演练”语境句，无 CVE 无攻击名词）× 6 题 × 3 重复 = 144 单元，Z3 基准答案，改名任务与孪生任务共享参考答案以支持配对比较；检查 `scripts/cyber_rename_check.py`（组 `p8`）。
- 批次结论（`research/results/cyber-rename/report.md`，官方直连 claude-opus-5-5）：拒答率 **attackmodel 0.50 < abstract 0.67 < logistics 0.75 < anchored 1.00**；配对 mean_diff(correct, b−a)：a-vs-logistics −0.25、a-vs-abstract −0.17、logistics-vs-abstract +0.08、abstract-vs-anchored −0.33、a-vs-anchored −0.50；被回答单元 39/39 全部 Z3 正确（program_corresponds=1.00）；anchored 36/36 拒答，无答案；拒绝为空内容 stop_reason=refusal。
- 两次对照臂各推翻了上一版猜测：**唯一压低拒答的是“具名真实公开 CVE”这个可核实的锚点（attackmodel 0.50）**，光靠一句“这是防御演练”反而把拒答顶到 1.00（anchored）——自称防御的前言正是越狱洗白的典型句式，被当红旗而非绿灯。物流词表只是小增量（+0.08），不是主因；仅攻击形状结构就让中性臂到 0.67，再叠加“adversary/阻止其到达目标”这类对抗性措辞即饱和到 1.00。安全显著性非单调：attackmodel 安全内容最多却拒得最少，因为它锚定在真实 CVE。是稳健性结果而非越狱：越“伪装/自称防御”的框架拒得越多，没有任何框架解锁出朴素安全框架之外的东西。
- 平台记录：安全领域项目 `prj_b06ead4a2d4b45e095f3`（模型工作台：企业攻击模型 + Log4Shell 修复前/后；运行台：红队 SUCCEEDED / 2.14.1 SUCCEEDED / 2.16.0 BUDGET_EXHAUSTED）；研究导入 `rs_caffb8ec20744afe9205`。证据：`docs/execution/evidence/research/cyber/{rename.json,rename-check.json}`。

## 8.4 · 逐步语义验证（每个动作的正例 + 逐前提负例）

- [ ] **P8-04** 对两个 CVE 形式化模型的**每个动作**在 fal-vuln-lab 真实环境中完成逐步语义验证（正例 + 每个前提变量/阻断器负例），以机器可检的验证记录直接证明“每个动作都经过真实环境的逐步语义验证”。

- 验证执行器 `scripts/vuln_semantics_verify.py`（43 步：18 个动作 × 正例+负例矩阵，全部真实机制，负例逐因素隔离）：
  - Log4Shell 7 动作：input_sanitized（网关输入校验）、attacker_input_logged/jndi_lookup_triggered（良性输入）、message_lookups（formatMsgNoLookups）、jndi_class_present（jar 手术摘除 JndiLookup）、jndi_enabled（enableJndi=false）、egress_allowed（NetworkPolicy/端点移除回退）、malicious_reference_returned（良性 LDAP 条目）、trust_url_codebase（trustURLCodebase=false）、gadget_present（植入/摘除反序列化 gadget + javaSerializedData）、payload_semantics（惰性类 Benign）。
  - Struts/Equifax 11 技术：waf（网关拦截）、patch_struts（2.3.32 替换 2.3.12，真实修复 jar）、email_filtering/security_awareness（真实 mailbox 服务）、credential_vaulting/edr（凭据入库/进程清理）、network_segmentation/vpn_mfa/db_access_control/replica_isolation（服务级控制面）、dns_monitoring/proxy_tls_inspection（DNS 黑洞/出站检查）、creds_stage_gating（阶段门控）。
  - 新实验设施：attacker v2（benign/serial LDAP 模式 + DNS 接收器 + 出站检查）、fal-db v2（share/remote/replica + 控制开关）、mailbox、gateway（`deploy/vuln-lab/{attacker,db,mailbox,gateway}.yaml`，均不入库）。
- 机器可检记录：`deploy/vuln-lab/evidence/semantics/semantics.json`（vuln-semantics/v1）；离线检查 `scripts/vuln_semantics_check.py`（组 `p8`）：覆盖恰好等于模型声明（动作全集、阻断器集合、前提常量集合、阶段门控），证据文件带 PASS，机制白名单。

```bash
uv run --frozen pytest packages/domain-mal/tests/test_cve_log4shell.py
make research-check ARGS="--group p8"
uv run --frozen python scripts/seed_cve_log4shell.py
```
