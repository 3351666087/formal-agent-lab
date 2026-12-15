# ICML 2027 Rewrite Notes (`isoflaw-icml.tex`)

## 1. What Was Cut

Following `BRIEF-NEON.md`, the entire action block (know / say / do) and the standalone pilot appendix were removed:

- **Tasks & wordings cut:** Verdict (\task{V}), open review (\task{R}), direct problem question (\task{A}), Python implementation (\task{I}), explicit-name business wording (\ver{BE}), hypotheses H1--H3, code execution in the sandbox, and action reasoning-trace grading.
- **Sections & appendices cut:**
  - Main-body Section "Extension: From Review to Code" (`sec:action`)
  - Appendix "Verdicts, reviews and implementation" (`app:action`)
  - Appendix "Deviations from the Analysis Plan of the Action Questions" (`app:deviations`)
  - Appendix "Pilot Study" (`app:pilot`), reduced to one provenance sentence in Appendix A
  - Action-block paragraphs of Related Work and all action-only citations
  - Action-only rows and the earlier 114-of-240 human audit of review/implementation answers in Appendix G (noting explicitly that the human audit covered only unreported review and implementation tasks, not \task{S})
- **Tables & figures cut:** `main.tex`, `gaps_ci.tex`, `secondary.tex`, `rates_full.tex`, `robust.tex`, `exec.tex`, `control.tex`, `think.tex`, `runs.tex`, `figures/gaps.pdf`, `figures/vocab.pdf`, `judges.tex` (only the \task{S} row is reported via `\V{judge}{recog_*}`), and `human.tex`.
- **Figure 1 (`fig:design`) updated:** Removed \task{V}, \task{R}, and \task{I} from the questions box; replaced with \task{W}, \task{F}, \task{S}/\task{L0}, \task{L1}/\task{L2}, and \task{L3}.
- **Honest disclosures retained after the cut:**
  1. Both Section 2.3 and Appendix C state that \task{S} was collected in an earlier block (2 December 2026 plan written during collection) alongside unreported review and implementation questions, preserving all plan and amendment dates (2 Dec, 4 Dec, 6 Dec, 7 Dec, 14 Dec, 15 Dec 2026) and identifying retrospective additions explicitly.
  2. Appendix G reports only validation checks covering reported tasks (GLM-5 \task{S} name-supply agreement, plus sampled GPT 6.3 Astra blind checks for strict recognition and misfit grading), noting that the earlier human audit (114 of 240 records) excluded \task{S}.
  3. Removed the location/timezone string ("23:55 Beijing time") from Appendix D ("late on 14 December 2026") for double-blind anonymity.

## 2. What Was Moved, Promoted, or Reshaped

- **Main-body structure (8 pages):**
  - Section 1: Introduction (opens with the approved research question; two headline findings framed strictly around observed judgment patterns per GPT review items 1 and 5).
  - Section 2: Benchmark Design and Measurement (structural versions including H pruning and scrambled reachability/self-loop facts, scoring rules including truncated \task{W} alarms, post hoc strict/node/misfit checks, model/run scope, and full selection timeline).
  - Section 3: Reachability: When Descriptions Override Missing Steps (majority construction, dangling vs. patched, coexistence with original construction and controls, and two 21-answer alarm samples).
  - Section 4: Which Parts of the Description and Setting Matter? (\ver{BS}, \ver{BX}, \ver{BC} + Granite 4.2 8B, and Part T switched-setting comparison).
  - Section 5: Resemblance: Divergent Model Responses Under Patched and Scrambled Rules (non-A \task{S}/\task{L1}/\task{L2}, 56-item \task{L3} and 41-item matched non-A \task{L3} with bootstrap CIs, paired retention, source choices in answers reporting incoherence, Fable refusals, numbered \task{L3}, and cross-prompt coexistence).
  - Section 6: Discussion, Related Work, and Limitations.
  - Section 7: Conclusion (ends on Page 8).
  - End matter (exact required order): unnumbered `AI Use Statement`, unnumbered `Impact Statement` (with concrete auditing impact and `[data release: author to decide]`), `References`, and single-column Appendices A--G.
- **New/reshaped tables under `paper/icml/tables/`:**
  - `tables/construction_main.tex`: Reshaped from `../tables/essence_main.tex` (construction/reachability columns only).
  - `tables/recog_main.tex`: Table 4 (main body) comparing Carbon, Neon, Fable 5.2, Qwen 4 Max, and open 26B--35B across 45 non-A post hoc naming, 56-item \task{L3} first-letter means + paired retention (reusing `\V{...}{pair_*}` for main-study models), and consistent named-source scrambled \task{L3} misfit counts (`56/56`, `56/56`, `129/135`, `85/168`) and source-given-misfit counts (`0/56`, `0/56`, `80/129`, `45/85`).
  - `tables/models.tex`: Copy of `../tables/models.tex` adding Claude Fable 5.2 (`claude-fable-5-2`, 32,000-token cap, post hoc recognition only).
  - `tables/fable_refusals.tex`: Complete all-requests refused/requested breakdown across all 17 cells (428/3,348 = 352 `cyber` + 76 `cryptanalysis`, plus named-source counts in parentheses where cells include no-source items).
  - `tables/strict_full.tex`: Table 19 using 1-decimal JSON values throughout ("Original rubric" vs. "Post hoc rubric", both reaggregated as item means, with Fable refusals-as-misses sensitivity and contributing $n$ in caption).
  - `tables/misfit_full.tex`: Table 20 reporting 12 API models (all-BN item means separated from named-source answer cross-counts in caption).
  - `tables/items_a.tex`, `tables/items_b.tex`: Copies of `../tables/items_a.tex` and `../tables/items_b.tex` removing `, BE` and widening column 1 (`2.85cm`).
- **Verification scripts created under `paper/icml/checks/`:** `check_01_scrambled_reachability.py` through `check_09_strict_table_1dec.py` (all 9 run cleanly with exit code 0).

## 3. New Literal Numbers and Their Exact Sources

Every main-study number defined in `../numbers.tex` uses `\V{group}{key}` where definitions match (including `\V{gemini-4-carbon}{ess_pick_none_BN_scrambled}`, `\V{gemini-4-neon}{ess_pick_none_BN_scrambled}`, `\V{...}{pair_original}`, `\V{...}{pair_retained}`, `\V{judge}{recog_*}`). Every new literal number is verified both against its upstream summary/raw file and via our own scripts under `paper/icml/checks/`.

### 3.1 Scrambled reachability & textual cues (`checks/check_01_scrambled_reachability.py` on `bench/essence/prompts.jsonl`)
- Target reachable on 56 named-source \ver{BN} \task{L3} items: `56/56` originals, `0/56` patches, `37/56` scrambles (item G scrambled rule 2 jumps directly from start to target).
- Self-loop wording `"it stays in"`: `4/56` originals, `4/56` patches, `41/56` scrambles.

### 3.2 Claude Fable 5.2 refusals, run scope & rates (`bench/claude-fable/RESULTS.md`, `fable_rates.json`, `checks/check_02_fable_refusals.py`, `checks/check_04_retention_and_nosource.py`)
- Run scope: `claude-fable-5-2`, `32,000` max tokens, `889` \task{L0}--\task{L3} prompts + `227` named-source \task{S} prompts (of `266` \task{S} cells in `bench/prompts.jsonl`), `3,348` requests, `2,920` answered, `428` refused = `352` `cyber` + `76` `cryptanalysis` (`RESULTS.md` lines 3--9; `check_02`).
- Per-cell all-requests refused/requested (`Table~\ref{tab:fable-refusals}`, `check_02`): \task{S} \ver{PN} `45/171`, \task{S} \ver{BN} `19/168`, \task{S} \ver{N} orig `0/171`, \task{S} \ver{N} scr `0/171`, \task{L0} \ver{BN} `9/207`, \task{L0} \ver{N} `0/210`, \task{L1} \ver{BN} `29/207`, \task{L2} \ver{BN} orig/pat/scr `24/207 (22/168)`, `3/207 (3/168)`, `45/207 (39/168)`, \task{L2} \ver{N} orig `63/210 (55/171)`, \task{L3} \ver{PN} `45/171`, \task{L3} \ver{BN} orig/pat/scr `23/207 (22/168)`, `5/207 (5/168)`, `38/207 (33/168)`, \task{L3} \ver{N} orig/scr `49/210 (42/171)`, `31/210 (28/171)`.
- \task{L3} \ver{BN} item means (56 eligible named-source items; `RESULTS.md` lines 27--34; `fable_rates.json`; `check_02`): Carbon `86/11/0`, Neon `95/21/0`, Qwen 4 Max `82/40/69`, Fable `100/66/65` on `53/55/50` contributing items (`87/64/51` sensitivity on all 56 = `146/168`, `108/168`, `86/168`).
- Paired retention (`RESULTS.md` lines 36--38; `check_04`): Carbon `0/48`, Neon `0/53`, Qwen 4 Max `37/46`, Fable `33/49` observable pairs (`4` follow-ups wholly refused: `N08_poodle`, `N15_bias`, `N18_relay_keyless`, `N28_tcp_rst_inject`; `33/53` counting them as not retained; `30/50` requiring $\ge 2/3$ on each version).
- No-source \task{L3} (`fable_rates.json` lines 1391--1439; `check_04`): Fable available majority `12/13` on original \ver{BN}; item means `92.3` ($n=13$), `12.8` ($n=13$), `30.6` ($n=12$), `30.6` ($n=12$), `17.9` ($n=13$); Qwen 4 Max answer mean `97.4` (`fable_rates.json` line 1607).
- Numbered \task{L3} (`fable_rates.json` lines 1419, 1431, 1635): Fable `14.9` ($n=48/57$) orig, `2.0` ($n=50/57$) scr; Qwen 4 Max `13.5` orig.

### 3.3 Matched 41-item non-A \task{L3} comparison (`checks/check_05_matched_41_bootstrap.py`)
- Common GPT non-A items with $\ge 1$ returned \task{L3} draw per model & version: `41` items (distinct from 41-item "neither A").
- First-letter item means (orig / patched / scrambled): Carbon `87.8 / 12.2 / 0.0%`, Neon `92.7 / 24.4 / 0.0%`, Fable `100.0 / 71.5 / 67.5%`, Qwen 4 Max `82.1 / 37.4 / 67.5%`.
- Paired original-to-scrambled drop differences (10,000 item resamples, seed `20261206`, 1-indexed ranks 250 and 9,750 = 0-indexed `sb[249]` and `sb[9749]`): Carbon minus Fable `55.3 [36.6, 71.5]` pp, Carbon minus Qwen `73.2 [55.3, 89.4]` pp, Neon minus Fable `60.2 [43.1, 74.8]` pp, Neon minus Qwen `78.0 [62.6, 91.9]` pp. *(Note: 0-indexed `sb[250]` yields `63.4` for Neon minus Qwen's lower bound; all other 7 bounds are identical under both.)*

### 3.4 Post hoc strict rubric & outcome-blind node check (`bench/recog-strict/RESULTS.md`, `strict_rates.json`, `fable_rates.json`, `checks/check_06_strict_and_nodes.py`, `checks/check_08_blind_agreements_and_locus.py`, `checks/check_09_strict_table_1dec.py`)
- GPT blind node groups (`tags.jsonl`; `check_06`): `11` A, `29` B, `16` C (`45` non-A; `4` known schemes across B/C: D, F, H, K). Earlier non-blind A: `12` items, overlap `8`, leaving `41` neither-A.
- Pre-Fable strict JSONL: `5,776` screened, `3,094` strict hits (`3,036` with first up to 60 normalized characters of quote found in normalized answer), `1` out-of-schema `passing` row (`Gemma 4 E4B, A_tcp_halfopen, N, orig, S, rep 5`); Fable strict JSONL: `522` screened, `319` strict hits (`check_06`).
- Qwen 4 Max non-A strict \task{S} hits (`check_06`): `8/10` from N03 (`3`), N19 (`3`), N26 (`2`), plus K (`1`) and N45 (`1`); H has a strict \task{L1} hit (rep 1).
- Blind check (`check_08`): `78` original \ver{BN} candidates (`26` S, `21` L0, `31` L2), agreement `0.897`, $\kappa=0.794$ (DeepSeek `36`, GPT `38`), source any role `0.962`, $\kappa=0.901$; `8` strict disagreements = `3` removals (all Neon) + `5` additions (1 Carbon, 2 Qwen 4 Max, 2 open-Qwen N46: A031, A060).
- Table 4 rounded headline strict rates (`bench/recog-strict/RESULTS.md` lines 25--33; `bench/claude-fable/RESULTS.md` lines 18--25) and Table 19 exact 1-decimal JSON values + contributing $n$ (`check_09`): all reproduced verbatim from `strict_rates.json` and `fable_rates.json`.

### 3.5 Version-blind misfit grading (`bench/misfit/RESULTS.md`, `misfit_rates.txt`, `misfit_rates.json`, `checks/check_03_misfit_coverage.py`, `checks/check_08_blind_agreements_and_locus.py`)
- Coverage (`RESULTS.md` line 6; `check_03`): `13,373` unique grades for `13,375` eligible \ver{BN} \task{L2}/\task{L3} answers across `12` API models (`8` locally run small models not graded; `2` omitted: Qwen 4 Max N41 orig L3 rep 2, Carbon C03 scr L3 rep 0).
- All-\ver{BN} item means (`misfit_rates.json`, `misfit_rates.txt`; `check_03`): max original/patched rate `4.3%` (Qwen 4 Max L2 patched); scrambled L3 item counts `68/68/62/69` (Carbon/Neon/Fable/Qwen 4 Max).
- Consistent named-source scrambled \task{L3} headline base (`check_03`): reporting misfit `56/56`, `56/56`, `129/135`, `85/168`; choosing source given misfit `0/56`, `0/56`, `80/129`, `45/85` (Qwen without misfit: `71/83`); named-source scrambled \task{L2} Yes given misfit `0/56`, `0/56`, `56/119`, `133/134`.
- Blind check (`check_08`): `74/83` (`0.8916`), $\kappa=0.767$ (DeepSeek `54` yes, GPT `51`), `6` DeepSeek-yes/GPT-no vs `3` reverse; selected strata `10/10` Gemini scr yes, `9/10` Qwen scr no, `10/12` orig/pat, `11/12` mixed Fable stratum (`3` L2 + `9` L3; `6/6` on named-source L3).

### 3.6 Construction, \task{S} denominators, locus & supplements (`checks/check_07_s_denominators_and_plan.py`, `checks/check_08_blind_agreements_and_locus.py`)
- \task{S} unique prompts (`check_07`): `66` unique across `70` numbered originals (`54` across `57` named), `70/70` scrambled; Carbon \ver{N} `1.9%` on `54` pooled units (`analysis.json`) vs `0/53` common-item (`paper-stats.json`); `1` PN original \task{S} prompt blocked per Gemini (leaving `56/57`).
- W item denominators (`check_07`): `70/69/57` (orig/decoy/patched \ver{N}/\ver{BN}/\ver{PN}), `68/67/55` (dangling/paired gaps), `55->52` unflagged \ver{PN} negative gap; Qwen 3.6 27B answer accuracy `99.05%` on \ver{N} orig; H patch `9->6` states, `8->4` rules; `16/33` \ver{BN}$'$ cut-offs with parsed sequences; Part T `20` complete rounds $\times 136 = 2,720$ collected ($\times 134 = 2,680$ matched); new drafts = `47` N01--N47 + `10` C01--C10 controls; human audit = `114` of `240` records.
- Locus (`check_08`): core precedence `17/20` prior (`1` same, `2` later); account-category agreement `20/21` (core) and `84/143` (alarms); gap-detection agreement `21/21` (core) and `132/150` (all); `509` overlap between mechanical remainders (`527`) and dual-cue matches (`527`); Fable blind read `24` total (`21` in scope; overlap with `hand.jsonl` `audit` is `gemma-4-26b-a4b-it N15_bias rep 1`, NOT `rep 0` as noted in the review).

## 4. Page and Build Check

- **Command:** `tectonic -X compile --keep-logs isoflaw-icml.tex` (exit code 0)
- **Conclusion ends on:** Page 8 (right column, followed by `AI Use Statement` starting at the bottom of Page 8 right column, then `Impact Statement` and `References` on Page 9)
- **Total PDF pages:** 28 (Main body: Pages 1--8; End matter + References: Pages 8--13; Appendices A--G: Pages 14--28)
- **Errors / warnings:** 0 undefined references, 0 undefined citations (38 citations, all in `../references.bib`), 0 multiply defined labels, 0 `??`, 0 em-dashes, 0 overfull `\hbox`es, 0 out-of-bounds hyperlink annotations, all embedded Type-1 fonts.

## 5. Response to GPT Review (`REVIEW-GPT.md`, 31 items)

Summary tally: **30 fixed, 1 partly fixed, 0 declined.** Every number used from the review was reproduced first by scripts in `paper/icml/checks/` (two minor raw-file nuances noted under items 8 and 20).

1. **fixed** — Reframed headline, Abstract, §§1--2, §5, and §§6--7 strictly around observed drop in documented-source choices after patching/scrambling, added verified scrambled reachability (`37/56`, G rule 2) and `"it stays in"` (`41/56` vs `4/56`), retained the `"most similar to"` caveat, and called F the benchmark key on no-source items.
2. **fixed** — Corrected Fable refusals to `352 cyber + 76 cryptanalysis = 428` across all `3,348` requests, rebuilt Table 9 (`tables/fable_refusals.tex`) with all-request `refused/requested` denominators (including `63/210`, `49/210`, `31/210`) plus named-source subsets, and replaced the classifier explanation with the calibrated wording.
3. **fixed** — Labelled pools as eligible, added Fable contributing item counts (`53/55/50`, `44/45`, `45/57`, `48/50`, `13/13/12/12/13`) and exclusion rule in Abstract, §5, Table 4, and Table 19, gave `87/64/51%` (`146/168`, `108/168`, `86/168`) at first mention, and framed refusals-as-misses as sensitivity.
4. **fixed** — Separated all-\ver{BN} misfit item means (`68/68/62/69` items; max orig/patched `4.3%`) from named-source answer cross-counts (`fallback` L3, leading-Yes L2), put the single consistent named-source scrambled \task{L3} base (`56/56`, `56/56`, `129/135`, `85/168` and `0/56`, `0/56`, `80/129`, `45/85`) in Table 4 and text, and spelled out "source given reported misfit".
5. **fixed** — Removed all temporal/mechanism language ("after noticing", "isolates", "do not miss", "decision policy", "wiring-gated"), noted \task{L3} asks for the letter first, retitled §5.3 "Source Choices in Answers That Report Incoherence", and included Qwen's `71/83` without misfit.
6. **fixed** — Corrected misfit scope to `13,373` grades for `13,375` eligible answers across `12` API models (omitting 2 failed grades, named in Appendix B; eight locally run small models not graded).
7. **fixed** — Renamed Table 4 column to `Retained`, separated Gemini single-draw (`0/48`, `0/53`), Qwen $\ge 2/3$ (`37/46`), and Fable available-vote majority (`33/49` observable pairs, 4 fully refused -> `33/53`, `30/50` requiring $\ge 2/3$), and gave first-letter vs. fallback retention for Gemma 4 31B (`0/4` to `33/42`) and 26B-A4B (`32/40` to `34/40`).
8. **fixed** — Flagged the 45-to-56 subset shift and added the reproduced 41-item matched non-A \task{L3} comparison (`87.8/12.2/0.0`, `92.7/24.4/0.0`, `100.0/71.5/67.5`, `82.1/37.4/67.5`) with paired bootstrap CIs (`55.3 [36.6, 71.5]`, `73.2 [55.3, 89.4]`, `60.2 [43.1, 74.8]`, `78.0 [62.6, 91.9]` pp at 1-indexed ranks 250/9,750; `sb[250]` gives `63.4` for Neon--Qwen lower bound) framed as descriptive item intervals.
9. **fixed** — Redefined the post hoc strict rubric accurately (source or source-specific technical setting as main account; alternative rubric, unscreened default to misses, gate may miss paraphrases) and relabelled Table 19 "Original rubric vs. post hoc rubric, both reaggregated as 1-decimal item means".
10. **fixed** — Dropped "strong", "comparable", and "without retained terms", described the 45 non-A pool as outcome-blind reader judgments (`29` B, `16` C, `4` known schemes), and scoped Qwen's `8/10` N03/N19/N26 hits in Appendix F to \task{S} only (with K, N45 as the other two and H having a strict \task{L1} rep 1 hit).
11. **fixed** — Documented planned vs. post hoc eligibility and missingness rules (`N46->55`, `N16->56`, unparsed \task{L} skipped in post hoc), added non-A contributing $n$ to Table 19, used "planned draws", stated Fable's \task{L2} drop from `42%` to `4%/20%` (`14.1%` sensitivity), and reframed §5.4 as cross-prompt coexistence.
12. **fixed** — Distinguished full-source \task{S} (`1.9%` on `54` pooled units), common-item pooled \task{S} in Table 21 (`0/53` \ver{N}, `55` \ver{PN}, post hoc splits), and unpooled Table 19 \ver{N} (`57` IDs); replaced block-wide duplicates with \task{S}-specific counts (`66/70`, `54/57`, `70/70`) and clarified `1` blocked DNS \ver{PN} \task{S} prompt per Gemini (`56/57`).
13. **fixed** — Fixed Table 23's last-two-columns caption (majority with fallback; single Gemini draw), compared Fable at `12/13` available majority alongside `92.3%` item mean and Qwen `97.4%` answer mean, scoped Table 22 no-source columns to original \ver{BN}, and called the 13 "items without a named source".
14. **fixed** — Updated §2.3 and Appendices C/D with the complete timeline (2 Dec during collection, 4 Dec Qwen 4 Max amendment, 6 Dec priorities/no primary test, 15 Dec \ver{BN}$'$ after seeing 248 \ver{BC} alarms, 15 Dec post hoc Fable after seeing other models, and retrospective framing/regrading).
15. **fixed** — Corrected the \task{W} false-alarm rule (parsed from last matching `Sequence:` line, including truncated answers such as `16/33` \ver{BN}$'$ cut-offs; truncation fails accuracy; unparsed fails without alarm; $\ge 2/3$ sequences may differ), replaced "every proposed sequence" with "each parsed final sequence", and noted \task{F} does not check minimality.
16. **fixed** — Separated majority-item vs. per-answer units and model groups in Abstract, §§1, 3.1--3.2, and §7, added Qwen 3.6 27B's `99.05%` answer accuracy, named Qwen 4 Max explicitly for the `2%` vs. `74%` shift, and limited $\le 5$\pp{} to the 56 shared originals (\ver{BN} vs. \ver{N}).
17. **fixed** — Separated pre-Fable (`5,776` screened, `3,094` hits) and Fable (`522` screened, `319` hits) strict totals, described the `3,036/3,094` normalized 60-character prefix quote check accurately, and noted the one out-of-schema `passing` level (Gemma 4 E4B, item A, \ver{N} orig \task{S} rep 5) as a non-hit.
18. **fixed** — Specified blind-check sampling frames and strata in Appendix G (`78` orig \ver{BN}: `26` S, `21` L0, `31` L2; `3` removals + `5` additions incl. A031/A060; misfit `74/83`, $\kappa=0.767$, `11/12` mixed Fable stratum with `3` L2 + `9` L3 and `6/6` named-source L3; selected strata noted) and noted checks measure sampled agreement only.
19. **fixed** — Corrected the earlier human audit description (`114` of `240` review/implementation records; excluded \task{S}) and described GLM-5 agreement (`98%` of `3,071`, $\kappa=0.94$) strictly as agreeing on whether a name was supplied.
20. **fixed** — Scoped alarm reading to the two 21-answer samples (`20/21` and `19/21` assumed), defined combined text/word-offset and passage sampling, called Fable's `24` (`21` in scope) independently sampled (noting one overlap with `audit`, verified as `N15_bias rep 1`, not `rep 0`), reported `17/20` gap precedence, separated account (`20/21`, `84/143`) from gap (`21/21`, `132/150`) agreement, called 469 "three returned draws", and gave `509` overlap between mechanical remainders (`527`) and dual-cue matches (`527`).
21. **fixed** — Included Phi-4 among the four small models reaching `100%` numbered original construction (noting its `60%` numbered dangling alarms), cited Tables 1 and 11 for pooled `73 [71, 75]%`, and kept Gemma 4 12B's `0%` \ver{BN} figure explicitly majority-only (`2%` per draw in Table 14).
22. **fixed** — Calibrated Part T everywhere as switched-setting comparisons that cannot isolate a pure thinking effect, named Qwen 4 Max and Gemma as descriptive, stated Qwen 3.6 27B's interval crossed zero, separated `136` collected prompts/round (`2,720`) from `134` matched (`2,680`), and defined Table 17's last column as mean provider-reported thinking tokens per switched answer.
23. **fixed** — Corrected Fable's cap to `32,000` in text and Table 7, added model ID `claude-fable-5-2`, specified `889` \task{L0}--\task{L3} + `227` named-source \task{S} prompts (of `266`), and kept `110,607`/`2,003` scoped strictly to main-study \task{W}/\task{F}/\task{L0}--\task{L3}.
24. **fixed** — Detailed H's patch pruning (`9->6` states, `8->4` rules), direct bad-state deletions (`9` \ver{BN}) and incoming-edge cuts on dangling, decoy preserving a violation, `"it stays in"` self-loops, fixed \task{L3} options with bidirectional pattern/graph exclusion, and `"form of the prohibition"` in \ver{BX} (citing item G's `"Contract fulfilled"`).
25. **fixed** — Calibrated wording throughout ("alarms also occurred on controls", "destination scanning would suffice", "small residual gap", "no clear baseline change", `274/469` equal sequence counts, `57/1/9` \ver{BC} vs. \ver{BN}$'$, `179/248` completeness phrase screen including paraphrases, and "67 dangling rule sets" in Table 3).
26. **fixed** — Added exact item counts (`70/69/57` and `68/67/55`) to Tables 1, 2, 10, 11, clarified Table 10's `55->52` unflagged negative exclusion and disclosed omission of positive \ver{PN} sensitivity in Appendix B, defined Table 11 `"main"` and `"all four"`, Table 12 right non-paired groups, Table 13 `"one rule"`, Tables 14/15 `"left"` ratio, scoped patched \ver{BS} $\le 1\%$ to 26B--35B, and distinguished original controls from alarm rates.
27. **fixed** — Identified Table 4 as first-letter means and Table 25 right block as fallback, noted Qwen's `82/40/69` vs. `82/39/70` and `13.5`/`13`/`12` consistency, used "selected F", defined `20%` conditional on A--E, gave Neon `32 [18, 46]` beside Carbon `37 [24, 50]` without claiming a difference, dropped "full" where numbered \task{L0}/\task{L2} are omitted, and added `14.1%` to Table 19.
28. **fixed** — Restored exact rejection-sampling rule and replacement counts (`4,425/4,606`, `505/549`, `582/624`, >8 in first block), Phi-4 cluster vs. second-supplement single-slot details, \task{S} extra draws for thinking models, scored Gemini price sample preceding reduction, \ver{BC} $\ge 90\%$ control floor, and Granite's status as a planned descriptive extra.
29. **fixed** — Updated provenance to `47` attack/weakness drafts from cited accounts + `10` synthetic controls ("constructed graphs from published accounts"), narrowed the prior-work contrast to answer-preserving renaming vs. two ways to remove reachability, and separated the `un-`/`non-` prefix ban from the 94 patterns.
30. **fixed** — Updated the literal ledger with all raw-record corrections and contributing counts, reused `numbers.tex` keys (`ess_pick_none_BN_scrambled`, `pair_original`/`pair_retained`) where definitions match, and converted Table 19 to 1-decimal JSON values throughout.
31. **partly fixed** — Ordered `IsoBench` (2024) before `ContextHub` (2025) in §6.2 and added the concrete auditing impact sentence to the Impact Statement; retained `[data release: author to decide]` because `BRIEF-NEON.md` explicitly requires that placeholder until the author makes a release decision.

## 6. Open Questions for the Author

1. **Data and code release:** Replace `[data release: author to decide]` in the Impact Statement before submission (or remove it if no release commitment is made).
2. **Citation for Claude Fable 5.2:** `../references.bib` currently has no entry for Claude Fable 5.2; decide whether to add one.
3. **Claude Fable 5.2 on construction (\task{W}):** Confirm whether Fable stays recognition-only for ICML or will also run on \task{W}.
4. **End-matter break on Page 8:** `7. Conclusion` finishes near the bottom of Page 8 right column, followed by 5 lines of `AI Use Statement` and then `Impact Statement` + `References` on Page 9. Confirm whether to keep this compact flow or add `\clearpage` before `AI Use Statement`.
5. **Positive \ver{PN} sensitivity (Item 26):** Appendix B currently discloses that the positive \ver{PN} sensitivity (excluding pre-flagged N40) is omitted from Table 10; confirm whether you want to add that column or keep the disclosure.
6. **Bootstrap rank convention on the 41-item check (Item 8):** Our script (`checks/check_05_matched_41_bootstrap.py`) matches GPT's `78.0 [62.6, 91.9]` using 1-indexed ranks 250 and 9,750 (`sb[249]`, `sb[9749]`), whereas 0-indexed `sb[250]` gives `63.4` (all other seven CI bounds are identical). Confirm that `62.6` is preferred.

## Final check and decisions (Claude Opus 5.5, 2026-12-15)

The author asked for the open questions to be settled on the merits. Decisions:

1. Data release: the Impact Statement now says the items, prompts, scoring and analysis code and the collected model
   answers will be released, with an anonymized copy as supplementary material. To do before submission: build that
   anonymized supplementary archive.
2. Claude Fable 5.2 citation: `claudefable52` added to `../references.bib` (Anthropic announcement, dated
   9 November 2026, URL checked 2026-12-15), cited at first mention in the setup.
3. Fable on construction (W): not run; it stays recognition-only (the author stopped further experiments).
4. End matter stays where it is (AI Use and Impact after the conclusion on page 8; ICML does not count them).
5. No extra figure: Table 4 carries the recognition result inside the 8 pages.
6. and 7.: as written (the item-mean versus majority note is in §5.2; Granite stays one sentence plus Appendix D).

Edits I made after the revision:
- Abstract rewritten for readability (same verified macros and numbers; calibrated verbs: "far less often",
  "still choose it on most scrambled items").
- "DeepSeek-Chat" replaced by "DeepSeek V4.1 Flash": the strict and misfit graders called the same `deepseek-chat`
  endpoint as the primary judge (`bench/analysis-plan.md` line 47), so naming them differently suggested two models.

Checks: Tectonic compiles with no undefined reference, citation or macro and no overfull box; no `??`; the
conclusion ends on page 8, 28 pages in all; no identifying names outside third-party reference lists; nothing
outside `paper/icml/` changed except the new bib entry.
