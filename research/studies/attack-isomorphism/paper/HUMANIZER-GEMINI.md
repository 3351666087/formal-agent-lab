# Academic Humanizer Pass: `paper/isoflaw.tex`

Venue register: AI conference (ACL layout), terse, direct, and results-first. Applied Layers 1–5 of `academic-humanizer/SKILL.md` (Layer 6 excluded; paper, not proposal), plus the advisor's five criteria (purpose/scope, evidence-boundedness, no unmotivated lists/metaphors/undefined terms, non-machine prose, no attribution of model differences to developer, open vs. closed weights, or model family).

---

## 1. Prose Audit (Pattern, Location, Fix)

### A. Disconnected short-sentence chains (note-like prose)
| Location | Pattern | Fix |
|---|---|---|
| Abstract (L56) | Short fragmented pairs (`...majority vote. None gave...`; `...reduced their errors. Reassigning labels...`) | Joined consecutive cause/contrast statements with `and` while keeping sentences $\le$30 words. |
| §1 Introduction (L61, L65, L67, L71) | 4-sentence chain of 7–15 word notes (L67); choppy openings in L65 and L71 | Joined paired statements (`Because reachability follows...`, `Prior work shows... and that...`, `Published attacks supply..., and we create...`, `naming the forbidden stage... and reassigning labels...`). |
| §2 Opening & §2.1 (L139, L141, L145, L147, L149) | 9-sentence chain averaging 10.8 words in L147; 6-sentence chain with a 4-word stub (`We call these attack-derived.`) in L149; choppy pairs in L139, L141, L145 | Merged L147 into 5 logical sentences carrying definitions cleanly; folded the stub in L149 into a parenthetical definition; joined paired predictions and setup notes in L139–L145. |
| §2.2–§2.3 (L153, L155, L157, L159, L163, L165) | Short chains across version definitions (`Those steps are now unusable.`, `The surrounding English sentences remain.`, 5-sentence 10-word-average chain in L165) | Connected each version's construction directly to its purpose (`while making every such rule unusable`, `checking whether...`, `whereas the numbered wording...`). |
| §3 Measurement (L170, L172, L174, L176, L186, L188, L190, L192, L194) | Every paragraph consisted of 6–7 disconnected 5–14 word sentences | Consolidated into 3–4 logical sentences per paragraph (e.g., contrasting reachable vs. unreachable scoring, planned vs. post hoc L3 parsing, run groups vs. confounded factors, and paired-interval conventions). |
| §4.1–§4.2 (L201, L205, L209, L215) | Disconnected short statements separating a claim from its quantitative evidence or test | Joined summary claims to their paired intervals/counts and linked remainder checks directly to the edge case (`a remainder can instead begin validly and omit a later step`). |
| §5.2–§5.3 (L258, L260, L262, L270, L274) | 5-word stubs (`No label keeps its place.`, `We cannot separate these changes.`) and 5-sentence chain in L270 | Folded stubs into their governing sentences and merged the three per-model outcomes in L270 into one parallel sentence. |
| §6.1–§6.2 (L283, L287, L293) | Short disconnected inferences (`A match in the answer... Business wording leaves...`, `Similar rates... We therefore matched...`, `This comparison is descriptive.`) | Connected premise to action (`Because similar overall rates need not come from the same items, we matched...`, `..., a descriptive comparison.`). |
| §7 Extension (L302, L304, L306, L308, L310, L312) | 4–6 sentence chains of 5–12 word notes in every paragraph | Merged task definitions (`\task{R}`/`\task{A}`, `\task{I}`), audit limitations, and the `\task{V}` shortcut explanation into logical sentences. |
| §8.1 Related work & §9 Conclusion (L327, L329, L333, L337) | Short disconnected literature summaries (`Both comparisons preserve the answer. We also test...`; 6-sentence chain in L333) and choppy conclusion pairs | Joined contrasting works (`whereas we also test...`, `whereas here faithful implementation...`) and paired consecutive findings in the Conclusion. |
| Limitations & Ethics (L342–L360) | Chains of 4–13 word notes across all 6 Limitations paragraphs and both Ethics paragraphs | Joined causally linked limitations (`Because deletions can change...`, `Neither... so we cannot explain...`, `Stored reasoning is also incomplete: ...`) and grouped AI-assistant roles logically. |
| Appendices A, C, D, E, F (L368, L372, L374, L410, L444, L448, L487, L493, L601, L603, L710, L712) | Short fragmented methodological notes | Joined adjacent dependent sentences while keeping every sentence concise. |

### B. Overlong or clause-stacked sentences (> ~30 words)
| Location | Pattern | Fix |
|---|---|---|
| §8 Discussion (L323) | 34-word sentence repeating `business items` | Moved `At its default setting` to the front and replaced the second `business items` with `ones` (27 words). |
| Appendix A (L370) | 37-word three-part parenthetical list sentence | Split into two sentences (19 and 16 words). |
| Appendix C (L444, L446, L450) | 37-word reduced-plan sentence (L444); 31-word `\ver{BS}` sentence and 32-word Phi-4 sentence (L446); two 34-word redraw sentences (L450) | Split L444 and L446 Phi-4 into two sentences each; tightened L446 `\ver{BS}` and both L450 sentences below 30 words while preserving exact macro order. |
| Appendix D (L487, L491, L493, L495, L505) | Sentences of 31–38 words across specification, scoring, deviations, `\ver{BS}`, and thinking switch | Tightened phrasing or split at semicolons so every prose sentence stays under 30 words. |
| Appendix E (L617, L625, L627, L631, L633) | Sentences of 30–39 words in verdicts, H2, H3, reasoning traces, and robustness | Tightened wording and separated the Gemma 4 26B verbatim trace quote into its own sentence (L631). |
| Appendix F & G (L712, L716, L747, L748) | Sentences of 30–33 words in validation design, audit, and deviations 6–7 | Tightened wording below 29 words without changing scope or meaning. |

### C. Layer 1 & Layer 2 tells (filler, over-claiming verbs, vague intensifiers, stiff connectives, `rather than`, referent drift, nominalisations)
| Location | Pattern | Fix |
|---|---|---|
| Abstract (L56) | Referent variation (`business descriptions` vs. `business wording`) | Standardized to `business wording`. |
| §1 Intro (L61, L65, L71) | Filler intensifier (`actually permit`, L61); `the words` vs. `the wording` (L65); `thinking` used without context before §3 definition (L71) | Removed `actually`; standardized to `the wording`; wrote `the thinking setting` on first mention in §1. |
| §2 (L139, L145, L155, L159, L165) | Colloquial `leave the answer alone` (L139); `rather than` (L145); filler `simply` (L155); over-strong watch verb `guaranteeing` (L159); stiff connective `Thus` (L165) | Replaced with `leaves the answer unchanged`, `Unlike specification-extraction benchmarks \citep{shen2025psmbench}, we supply the rules directly`, `by scanning the destinations alone`, `need not remove every resemblance`, and `therefore`. |
| §3 (L172, L188) | Referent variation (`response` vs. `answer`, L172; `an alarm` vs. `a false alarm`, L188); stiff `likewise` (L188); `rather than majority votes` (L194) | Standardized to `answer` / `only ``none'' is correct`, `a false alarm`, removed `likewise`, and recast L194 as `not majority votes`. |
| §4.1–§4.3 (L203, L207, L228) | Filler `simply` (L203); wordy nominalisation `At the level of individual answers` (L207); stiff `thus` and vague referent `The errors` (L228) | Cut `simply`; tightened to `Across individual answers`; replaced with `False alarms therefore occur`. |
| §5.1–§5.3 (L252, L254, L258, L260, L270) | Referent variation: `forbidden outcome` (L252) and `forbidden state` (L258) after `bad state` was defined; `narrative requirement` (L254) vs. `process requirement`; `sequence rate` / `sequences` (L254, L270) vs. defined `false-alarm rate` / `false alarms`; imprecise `comparison with numbers includes zero` (L260) | Standardized to `bad state`, `process requirement`, `false-alarm rate` / `false alarms`, and `interval against numbers includes zero`. |
| §6.1–§6.2 (L281, L283, L291, L293) | Referent drift (`what the rules are about` vs. `what problem the rules address`, L281; `open summary question` vs. `summary question (\task{S})`, L283); nominalisations (`interpretation of persistence`, L291; `rejection of all options`, L293) | Standardized phrasing to match §3; recast nominalisations as verbs (`makes persistence harder to interpret`, `rejecting all options`). |
| §8 Discussion (L319) | Referent shift (`a reader` vs. `a model`) | Changed `a reader` to `a model` to match §2.2. |
| §9 Conclusion (L337) | **Defined-term collision**: `nearly eliminates the remainder` used `remainder` (defined in §4.2 as a leftover path sequence) to mean remaining false alarms | Replaced with `eliminates almost all remaining false alarms`. |
| Limitations & Ethics (L342, L344, L346, L350, L358) | `rather than` (L342, L350, L358); watch verb `establishes` (L344); vague intensifier `substantially` (L346) | Replaced `rather than` with `without reproducing`, `not code-review ability`, `not exploit code`; replaced `establishes` with `shows`; removed `substantially`. |
| Appendices B, D, E (L435, L495, L507, L627) | Stiff `nevertheless` (L435); vague intensifier `far above` (L495); watch verb `confirm` (L507); redundant hedge `slightly` next to an exact number (L627) | Replaced with `still`, `above`, `verify`, and cut `slightly`. |

*(Em-dashes: 0 present in the input draft; 0 in the edited draft. `Moreover`/`Furthermore`/`Additionally`/`Notably`/`not only... but`: 0 present.)*

---

## 2. Claims Softened or Given an Evidence Pointer

- **§1 Introduction (L69)**: Moved `(Table~\ref{tab:essence})` onto the numbered-labels claim (previously only on the following sentence) and added `(post hoc; Table~\ref{tab:origin})` to the paired-construction claim (`\V{origin}{also_constructed}` of `\V{origin}{alarms}`), using the two tables already cited in that paragraph.
- **§1 Introduction (L73)**: Split `(Tables~\ref{tab:recog} and~\ref{tab:pairs})` so the summary-naming claim points directly to `(Table~\ref{tab:recog})` and the scrambling claim points directly to `(Table~\ref{tab:pairs})`.
- **§1 Introduction (L73)**: Sharpened the closing scope/limit sentence (`Our results cover small English processes in one template and do not explain why models respond this way or differ from one another.`).
- **§4.1 (L201)**: Added `(Table~\ref{tab:ess-e2})` (already cited in the preceding sentence of the same paragraph) to the protocol-name dangling vs. patched false-alarm sentence.
- **§4.1 (L205)**: Replaced the vague unbacked opener `On originals alone the wording contrast looks small.` by tying it directly with a colon to the exact bound (`\V{ess_big}{bn_n_abs}\pp{}`) and `(Table~\ref{tab:ess-e4})`.
- **§4.3 (L228)**: Added `(Table~\ref{tab:origin})` (from the immediately preceding paragraph of §4.3) to the opening comparison of alarm rates when no rule leaves the start.
- **§5.3 (L270)**: Added `(Table~\ref{tab:ess-tsw})` (from the immediately surrounding paragraphs of §5.3) to the planned five-model Qwen thinking-switch contrast.
- **§9 Conclusion (L337)**: Attached `(Table~\ref{tab:essence})` directly to the numbered-items claim and `(Table~\ref{tab:origin})` directly to the business-wording coexistence claim, and joined the two wording-supplement claims so both sit directly next to `(Table~\ref{tab:wording})`.
- **Limitations (L346)**: Softened `changes some estimates substantially (Table~\ref{tab:pairs})` by removing the unquantified intensifier `substantially`.
- **Appendix D (L495)**: Softened `far above the rate with \ver{N}` to `remaining above \ver{N}`.
- **Appendix E (L627)**: Removed `slightly` before the exact paired estimate `(\V{all}{know_PN_BN_ci}\pp)`.

---

## 3. For the Author (Found but Not Changed)

1. **Promotional term in Figure 2 caption (`L638`, untouched figure environment)**: The caption of Figure~\ref{fig:gaps} refers to `closed frontier models`, whereas the rest of the paper consistently calls this group `the three closed models` (and avoids promotional labels like `frontier`). Consider changing `closed frontier models` to `the three closed models` in that caption.
2. **Terminology consistency inside table captions (untouched table environments)**:
   - Table~\ref{tab:wording} caption (`L246`) says `forbidden state`, whereas §2.1 defines the term as `bad state` (and §1 uses `forbidden stage` before §2.1).
   - Table~\ref{tab:essence} (`L182`) and several appendix table captions use the column label `Filled` where the main prose (§4.2, `L215`) defines the concept as `remainder`. Adding `(remainders)` in Table~\ref{tab:essence}'s caption would make the link immediate.
3. **Unquantified intermediate step in the Abstract (`L56`)**: `Naming the forbidden stage directly lowered those errors` gives no percentage in the abstract, unlike every other empirical claim in the abstract (the exact `\V{bx_large}{bn}\%` to `\V{bx_large}{bs}\%` drop appears in §1 and §5.1). Because adding macros is out of scope for this pass, consider whether to include `\V{bx_large}{bs}\%` in the abstract.
4. **Pooled small-model numbered construction rate without a matching pooled table row (`L209`)**: `with a pooled construction rate of \V{ess_small}{W_N_ci}\% on numbered originals` has no table pointer because Tables~\ref{tab:essence} and~\ref{tab:ess-wf} report per-model rows without a pooled small-model summary row. Consider either citing `(Table~\ref{tab:essence})` for the underlying per-model rates or adding a pooled row to Table~\ref{tab:ess-wf}.
5. **Run-group labels in the Abstract and §1 (`L56`, `L69`, `L308`)**: No sentence in the paper attributes a model difference to developer, open vs. closed weights, or model family, and §3 (`L186`), §5.3 (`L274`), and Limitations (`L348`) explicitly warn that these factors vary together. Even so, the Abstract and §1 use `the three closed models` and `the seven 26B--35B models` as shorthand before §3 explains that those groupings are post hoc run descriptions. If your advisor reads the abstract in isolation, you may want to verify that the shorthand cannot be misread as an open-vs.-closed claim.
6. **Concept ordering for `thinking` (`L56`, `L71`)**: `thinking settings` appears in the Abstract and `the thinking setting` in §1 before `\emph{thinking}` is formally defined as a platform setting in §3 (`L186`). If strict define-before-use is enforced on page 1, a brief parenthetical `(a platform setting)` on first mention in §1 would close the gap.
7. **Layout check**: Compiled cleanly with `tectonic -X compile --keep-logs isoflaw.tex` (0 errors, 0 overfull boxes, 0 unresolved references/citations, 0 `??` placeholders). The main text ends on page 8, and the heading `Limitations` remains on page 8 (total PDF length: 36 pages).

---

**Verification confirmation:** No `\V{...}{...}` macro (all 374 preserved in exact form and order), typed number, citation key, `\label`, table, figure, TikZ code, equation, preamble line, or verbatim quoted prompt/answer text was altered.
