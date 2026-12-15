# Review the ICML draft for rigor

You are a peer reviewer and co-author checking `paper/icml/isoflaw-icml.tex` (compiled: `isoflaw-icml.pdf`), the ICML
2027 version of the IsoFlaw paper, written by Gemini 4 Neon from the ACL version `paper/isoflaw.tex` under the brief
`paper/icml/BRIEF-NEON.md`. Read the brief to know what the draft was asked to do (the action block was cut on
purpose; the recognition differences between models are meant to be a main result). Neon's notes are in
`paper/icml/NOTES-NEON.md`.

Your job: find every place where the draft is not rigorous. In particular:

1. **Numbers.** Every number must match its source: `paper/numbers.tex` macros (as compiled), the tables, and the
   new result files `bench/recog-strict/RESULTS.md` + `strict_rates.json`, `bench/claude-fable/RESULTS.md` +
   `fable_rates.json`, `bench/misfit/RESULTS.md` + `misfit_rates.txt`, `bench/recog-node-check/`. Check the literal
   numbers Neon lists in `NOTES-NEON.md` and any it did not list. Check that each number is described with the right
   denominator, subset (all 56 items, 45 without GPT's group A, numbers-only, protocol names), task and aggregation
   (item means vs majority of three).
2. **Claims stronger than the evidence.** Causal language about model differences (developer, size, thinking and
   training vary together); "understands" or "reads structure" where the data show a choice pattern; post hoc
   analyses not labelled post hoc; Claude Fable 5.2 added after other results were known; refusals; the L3 wording
   "most similar to" with "None of these" last.
3. **Consistency.** Definitions used the same way throughout; abstract, introduction, results and conclusion agree;
   no dangling references to the cut action block (tasks V, R, A, I, H1-H3, BE) except the disclosure that an earlier
   block asked review and implementation questions; table captions match table contents.
4. **Honesty of the cut.** The draft must not imply that task S was collected alone, or that the old human
   validation covered questions it did not cover.
5. **Format.** ICML 2027 rules: main body at most 8 pages, anonymous, required AI Use Statement and Impact
   Statement before References.

Do not edit the draft. Read only `paper/` and `bench/`; do not open `成果展示/`, `会面准备/`, `报告/`,
`逆向验证汇报/`, `poster/` or `bench/sshproxy/`. You may run scripts to recompute values from the JSON/JSONL files.

## Output

Write `paper/icml/REVIEW-GPT.md`: a numbered list, most serious first. Each item: location (section and line in
`isoflaw-icml.tex`), the problem, the evidence (file and value), and the exact fix (replacement text where useful).
Mark each item `must fix` or `should fix`. End with one paragraph on whether the main line is supported as written.
