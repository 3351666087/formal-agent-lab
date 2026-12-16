# IsoFlaw rewrite | 14 December 2026

## Editorial choice

**IsoFlaw: How Names and Descriptions Affect Language Models’ Judgments About Rules**. This names the object of judgment and the variation we observe. The first paragraph asks the general question without specifying an apparatus or making security the domain of the claim.

Alternatives:

- *What Do Language Models Follow When They Judge Rules?* Shorter, but it hides the contrast.
- *What Rules Permit and What Their Names Suggest: Testing Language Models with IsoFlaw*. More explicit about the conflict, but less clear about the requirement sentence.

I used a new main-text outline, retaining the ACL setup, item G diagram, data, tables and documentation. The order is evidential, not chronological:

1. **Problem and discriminating predictions.** A reachable violation in a familiar process is compatible with both readings. Compare changes that preserve reachability with changes that reverse it. For resemblance there is no uniquely right similarity judgment; track source choices instead.
2. **Test setting and measurement.** A published account supplies a source name. Reachability needs no such source. Define the two cuts, positive controls, wordings, questions and units before reporting results. Explain why removing an incoming rule is a weak negative.
3. **Construction.** Compare the cuts within a wording, then hold the cut fixed. Check the original for the very same model and item. Examine where the proposed sequence first goes wrong and compare attack-derived and ordinary processes side by side.
4. **Description and run settings.** Show BN, BS, BX and N on one denominator (Table 3). The requirement, assignment of labels and thinking setting answer different questions. Part T is a check on interpretation of group differences, not a wording manipulation.
5. **Resemblance.** Separate volunteered names, hints and choices. Lead with the planned first-letter comparison, pair choices across scrambling, show parser sensitivity, then return to construction on unnamed items.
6. **Extension and interpretation.** Separate review from implementation, place H1 and H2 in the task comparison, and distinguish the wording contrasts H3 and BE. The full action table and the original measure labels are in the appendix. The limitations and disclosures follow the conclusion.

The first block (including S) preceded the construction and further recognition block. The latter was specified after an external review identified the verdict shortcut. The December 7 supplement followed interim results, including results awaiting redraws. The December 14 supplement followed the final results, December 12 descriptive comparisons, price sample and setting checks. The new framing is retrospective. The origin split was already described before the second supplement; the script below reproduces it rather than claiming a new prediction.

## Reproduction

From the study root, using stored answers only:

```sh
python3 bench_essence_origin.py
/private/tmp/claude-501/-Users-null3351-Code-formal-agent-lab/01cae5b1-0b6f-4794-b443-2f292ba8e07d/scratchpad/pvenv/bin/python paper/make_tables.py
(cd paper && tectonic -X compile --keep-logs isoflaw.tex)
```

The first command uses the standard library and local modules. The second also works with a Python environment containing NumPy and Matplotlib. It regenerates the full paper inventory, including the two existing plots. The first command writes `paper/data/origin.json`; the second consumes it and the prior analysis JSON. No inference runs are needed. The tables of items have a small column-width adjustment to eliminate two overfull lines.

### What the first command measures

- **Origin (Table 2, post hoc).** Use the main scorer's current-prompt filter, last successful draw, W sequence verdict, three-repetition majority, seven-model group and graph test for an outgoing rule. The origin field is the one from `paper-stats.json` (bench_paper), not availability of an attack name. N47 is a weakness-derived item without a named source. A has no BN wording. Patched denominators include every BN item, not just the subset with a dangling version. Per-model alarm totals are checked against the stored E2 marginals.
- **Counts:** no exit, 102/189 attack-derived vs 32/56 controls (27 vs 8 items); exit, 32/196 vs 7/28 (28 vs 4 items); patched, 6/399 vs 0/84 (57 vs 12 items). These reproduce the showcase. They are repeated observations on shared items, not independent trials. No significance or equivalence test.
- **Paired construction (post hoc).** Of the 173 model–item pairs with majority alarms on dangling BN, all 173 have majority valid construction on original BN. The two majorities are within the same model and item, not a link between individual draws. This is stronger evidence than comparing the two marginal rates. The script also checks numbered originals and the absence of numbered dangling sequences for the ten larger models.
- **First step (post hoc).** Of 527 BN alarm sequences classified as remainders in the seven-model group, 418 start at an unreachable state. The script checks the first listed rule against the reachable set of the displayed machine, not just inequality with the initial state. The original classifier permits a prefix before a missing step. The original “Filled” rates are unchanged.
- **Recognition (post hoc).** The exact source-family or class patterns match 43/57 original PN rule texts. On the 56 BN items with a source, Table 19 gives the count choosing that source originally, on both versions, and only after scrambling. It uses the planned first letter and the post hoc final-choice fallback separately, with missing and cut-off choices scored wrong. Both marginals for every model and reading are checked against E5. Examples: Qwen 4 Max retains 37/46, Gemma 4 26B-A4B 32/40, Carbon 0/48 and Neon 0/53 under the planned reading. Gemma 4 31B goes from 0/4 to 33/42 with the fallback. These are counts of items, unlike the individual-answer 52–69% in the breakdown of choices.
- **Prompt and graph checks.** The script computes shortest paths, the number of BN dangling items also losing a direct edge, whether the displayed event phrases change between BS and BX, verdict cells and final-rule positions. It checks the bad-state shortcut on every original and patch. It verifies the item G example from BS and BX draws (3 vs 0 sequences). For the legacy pilot it counts the stored credential summaries, literal KRACK mentions and neutral responses via round2_data. The vulnerability/protection interpretations remain the historical unblinded rater's, not new automatic labels.

### What the second command adds

- Table 3 displays existing BX group rate and interval macros for BN, BS, BX and N together. Each uses 1,407 answers. A table keeps both the wording changes and the different scales legible without implying equal spacing or a time trend. Differences use unrounded paired estimates, not subtraction of displayed rounded percentages.
- Table 20 uses the existing E5 first-draw statistics for all models on the cells reduced to a single draw for Gemini, including both L3 readings. The planned Gemini total comes from the existing coverage field. The matched-choice table is generated alongside this sensitivity table.
- Existing cut-offs, redraws, switches, actions, uncertainty estimates and validation results still come from the prior files. The 5,334 original macro definitions are unchanged. No new references or bibliography entries.

## Corrections and claims not carried forward

- Not every item has every rendering. There are 70 originals, 69 BN, 57 PN, 56 with both and 68 dangling versions, 67 of them BN. The 58 attack-derived items include a documented weakness without an attack name. The business comparison is not a comparison of PN with BN.
- The showcase total of 194,617 covers the two main blocks only, not the supplements. A majority success is not a claim about every draw. The three closed models have no majority alarm on any main dangling item but have eight individual alarms, all Qwen 4 Max. Its BN baseline of 2% is an answer rate.
- A dangling version need not keep every flawed rule: nine BN cuts also delete a direct step to the bad state. Patching prunes intermediate states in H. The requirement and the label mapping stay fixed, not the entire displayed list. The contrast cannot identify the effect of a single visible final rule.
- The archived text's shortest-path range of one to three steps is wrong. Breadth-first search gives one to six. H has two designated flawed steps on a longer path. The last listed rule is a target on 66 originals, not the archived 65. Neither correction changes an existing value macro.
- The high share of remainders does not mean all start at unreachable states, or that a model imagined a particular missing step. A single quotation illustrates one reading, not its frequency.
- BN versus N changes the requirement too. BS adopts the form of the prohibition, not the literal numbered name. BX permutes the full item dictionaries before deletion. The displayed event-phrase multiset changes in **all 67** dangling comparisons, even though the full label inventories agree. The name inside the prohibition changes too. I dropped “word for word identical” and the inference that familiarity alone explains the reduction. Coherence changes as well. An interval containing zero is not evidence of equality.
- The setting comparison is not a randomized concurrent intervention. Draws were a week apart, Qwen 4 Max also changed endpoint, Gemma uses minimal rather than off, and the cap limited four models to two complete rounds. The groups do not identify a developer, model family, weight-access or size effect.
- Source selection on a scrambled process is persistence of an association, not necessarily an incorrect similarity judgment. The shuffle need not remove every similarity. PN often supplies the vocabulary. The choice list, propensity to pick any option and response parser matter. I dropped claims about “understanding”, exclusive reliance on words, or absence of any association when the name is not output.
- V can be answered from the last state and its incoming rules. H1 is not a knowledge gap. H2 compares separate conversations, not action taken after receiving a review. Silent deviations can be errors. The judge's overall agreement does not resolve uncertainty on original reviews or complete the omitted escalation.
- I removed the unverified public-release promise and the claim that every source attack has been patched. The 12 controls support occurrence outside attack-derived items within this template, not prevalence in other domains.

## Decisions for the authors

1. **Release and anonymity.** Decide what can actually be deposited, especially raw provider outputs and traces, and supply an anonymous artifact location if available. I recommend releasing the items, scorer, reproducible tables and redistributable answers.
2. **Validation.** Decide whether to complete the originally triggered review audit before submission. I recommend doing so if feasible, with a dated amendment. Current primary estimates retain the original human labels, not the non-blind corrections.
3. **Wording and scoring.** Keep the historical ambiguous prompts and both choice parsers for this paper. A strictly identical displayed-word control would need a new experiment. Do not replace the current data with a revised prompt under the same condition name.
4. **Disclosure and venue.** The AI statement uses the supplied drafting and editing history. Confirm that the Gemini and Claude edits apply to the submitted version. This pass used GPT and no model calls. Keep the anonymous ACL build until the venue is chosen.

## Delivery check

The conclusion ends on page 8 before Limitations. The appendix retains every prior table and both plots. Tectonic and BibTeX resolved the references and citations. I checked macro uses against the generated definitions and searched the rendered PDF for question-mark placeholders. There were no missing values or overfull boxes. The log retains ordinary ACL underfull-box messages and XeTeX's notice that it ignores inputenc.

## Second pass after independent reproduction

The title, sequence of evidence, corrected path lengths and final-rule count, supplement boundaries and scope of the extension stay as in the first pass.

- **First page.** The introduction now explains the ambiguity of success on familiar positives. A rewrite that keeps the flaw cannot reveal what happens when the path disappears but the final step stays. The introduction reports the paired cuts, business versus numbered wording, paired construction, the no-exit origin stratum, the two wording supplements, the switch and the two recognition outcomes. It ends on page 1 with the scope and explanatory limit. The abstract includes the 72-point maximum within-model difference and the review/implementation rates for the three closed models.
- **Discussion.** The answer now precedes the consequences for evaluation. The only substantive qualification to the requested wording is “did not guarantee” rather than “did not predict.” The 173/173 conditions on a false alarm, not on success on the original. It shows that original success can coexist with failure after a cut. It does not estimate predictive accuracy or establish statistical independence. The setting comparison likewise does not isolate a mechanism or explain the between-model difference.
- **Related work (§8.1).** I restored 18 citations from the archived paper, for 57 of its 65 keys. The block contrasts the answer-preserving variations in ContextHub and IsoBench with changing reachability, distinguishes following a given sequence from constructing one, and compares the protocol evaluations. The extension is positioned against premise criticism, tool use, stated versus applied judgments, code generation and user studies. Item H now cites Lowe at its first detailed mention. The pilot also cites the KRACK source directly. No bibliography entries were added.
- **Readability.** Results now lead with the fixed factor and the observed contrast rather than instructions to the reader. The majority-vote and individual-answer comparisons remain separate. The main model table is on page 4, before the two smaller comparison tables on page 5.

### Deliberate citation omissions relative to the archive

- `gick1980analogical`: human analogy experiments; the model analogy studies cover the narrower comparison here.
- `gu2026simpletom`, `huang2026valact`, `schmied2025greedy`: theory of mind, moral choice and agent decision-making. The extension now focuses on paired judgments, tool calls, risk and implementation rather than a general account of action.
- `petrov2026brokenmath`, `rahman2024faultymath`: theorem proving and faulty mathematics problems. The general premise and sycophancy papers plus the code-specific studies are closer to the review task.
- `firouzi2026iac`, `patir2026sok`: infrastructure-specific development and a broader secure-generation survey. The direct warning, program and user studies support the claims retained here.

### Reproduction and delivery

No new answer analysis was needed. The second command in **Reproduction** now also emits three values from the existing `data/origin.json`: `origin/also_constructed` sums the observed successes within the alarm cells; `origin/idle_attack_pct` and `origin/idle_control_pct` divide alarms by pairs in their respective no-exit strata. These are the existing Table 2 comparisons, not new tests. The original equality assertion guards the two distinct counts in 173/173.

I regenerated the tables and macros, compiled with Tectonic and inspected the rendered first and eighth pages. Limitations starts in the right column on page 8 (y ≈ 606 pt); the PDF has 37 pages. All 5,470 prior macro definitions, including the original 5,334, are unchanged. The source retains the previous table inputs, figures and labels. All 374 macro calls resolve. The logs contain no unresolved references, citation errors or overfull boxes, and the PDF has no unresolved-value markers.

## Final check and corrections (Claude, after the language pass)

Order of work on 2026-12-14: GPT wrote the draft and revised it once after review; Gemini made the language pass
(`HUMANIZER-GEMINI.md`); the changes below came last.

**Checked independently, with separate code on the stored answers.** The origin table (102/189, 32/56, 32/196,
7/28, 6/399, 0/84); 173 of 173 alarm pairs with a valid construction on the original; 527 remainders, 418 of them
starting from an unreachable state; shortest paths of 1 to 6 steps (11, 36, 11, 6, 5 and 1 items); 9 cuts that
also delete a direct step; 43 of 57 protocol texts matching a source pattern; the retained source selections of
all 19 models under the first-letter reading. All agree. `bench_essence_origin.py` and `make_tables.py` rerun to
byte-identical `origin.json`, `numbers.tex` and tables. The language pass changed no macro, typed number, citation
key or quotation (compared mechanically before and after).

**Changed in the text.**
- Abstract: says which models were run; gives the paired result (173 of 173) and the numbers for the direct
  prohibition; ends with the answer to the question.
- Introduction: one sentence on where the question arises; IsoFlaw introduced by name and size; attack-derived
  items and business controls counted; the answer stated before the evidence; the model groups defined on first
  use; the extension result added.
- Section 2 names the two judgments (reachability, resemblance) where they are first used.
- Section 4.3 says why the comparison is split by whether a rule leaves the start (such cuts are more frequent
  among the controls).
- Section 7 now reports the H1 outcome (16 models after correction, 4 after every sensitivity check) next to the
  reason it is not read as path following. The pooled explicit-name and direct-question estimates moved to
  Appendix E.
- Discussion opens with the answer and both halves of the evidence, then the measured consequence for testing
  (a test on original and patched items alone would not show these errors). Related Work is its own section.
- Moved out of the main text to keep it within eight pages: the nine direct-step cuts and the pruning in item H
  (now in Limitations), the median word overlap (Appendix A), one per-model example in Section 6.3, and a
  discussion paragraph comparing Qwen 4 Max across the two judgments.
- Captions: "remainder" tied to the Filled column of Table 1; "bad state" in Table 3; "the three closed models"
  in the gaps figure.

**State.** 37 pages; the main text ends on page 8, where Limitations begins. No unresolved reference, citation or
value; no overfull box. Nothing committed.

**Chinese report and showcase page, corrected the same day** (at the author's request): shortest paths 1 to 6
steps; 418 of 527 remainder sequences start from an unreachable state; the last rule is a flawed rule in 66 of 70
items (the report said 65); nine business-worded dangling cuts also delete a direct step from the start. The
report's template now takes these from the `audit` values in `numbers.tex`.

## 15 December 2026: the reading of the false alarms and the third supplement (Claude Opus 5.5)

At the author's request ("写进论文"), the post hoc reading (report 4.9) and the third supplement with its redrawn
baseline (report 4.10, Amendments J and K) are now in the paper.

- Main text: two sentences in 4.2 (sample of 21 read, 20 assume the step; screen 529 of 546); a new 5.3 "A statement
  that the list is complete" (BN' 38% to BC 18%, -20 [-23, -16] pp; every model falls; control at least 91%; 179 of
  248 remaining sequences repeat the sentence); rows BN' and BC in Table 3; one sentence each in the abstract,
  introduction, discussion and conclusion; limitations and the AI-assistant paragraph updated.
- Appendix E (reading: method, readers, results, mixed prompts, patched rules, scope; Table 21) and Appendix F (plan,
  redrawn baseline, results, remaining sequences, Granite 4.2 8B; Table 22).
- To stay within eight pages: shorter introduction (third and fifth paragraphs), "Order of the experiments", 4.1 (small
  models), 4.3, 5.2 (event phrases; the small-model paragraph is left to Appendix D), 5.4 (descriptive comparisons),
  6.2 (numbered choices) and one sentence in Section 7.
- Numbers: make_tables.py reads copies of supplement3-stats.json, supplement3-posthoc.json, supplement4-stats.json and
  locus-stats.json in data/; the blind check's counts are in data/locus-blind-check.json, with their source. All
  earlier macros are unchanged.
- State: 39 pages; the conclusion ends at the foot of page 8 and Limitations starts on page 9; no unresolved reference
  or macro. Not committed.
