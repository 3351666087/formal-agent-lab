# Rewrite IsoFlaw as an ICML 2027 submission

You are writing the ICML 2027 version of the IsoFlaw paper. The current paper is `../isoflaw.tex` (ACL format, about
37 pages with appendices; its PDF is `../isoflaw.pdf`). Read it in full first. Write the new paper anew in the ICML
format; do not convert the old file line by line.

## Where to work

- Working folder: `paper/icml/` (this folder). Write only here: `isoflaw-icml.tex`, new table files under
  `paper/icml/tables/` if a table must change shape, and `NOTES-NEON.md`.
- Read-only: everything else. Do not edit `../isoflaw.tex`, `../numbers.tex`, `../tables/`, `../figures/`,
  `../references.bib` or anything under `bench/`. Do not run git.
- Read only `paper/` and the result files named below. Do not open `成果展示/`, `会面准备/`, `报告/`,
  `逆向验证汇报/`, `poster/` or `bench/sshproxy/`.
- Use the old paper's inputs by relative path: `\input{../numbers}`, `\input{../tables/...}`,
  `\includegraphics{../figures/...}`, `\bibliography{../references}`.
- Compile in this folder with `tectonic -X compile --keep-logs isoflaw-icml.tex`.

## Format (ICML 2027; the template is in `style-download/icml2027/`)

- `\usepackage{icml2027}` without `accepted` (anonymous submission). Start from `example_paper.tex` for the preamble,
  title block and end matter; `\bibliographystyle{icml2027}`.
- Main body at most 8 pages, figures and tables included. The conclusion must end on page 8 at the latest.
- After the main body, in this order: an unnumbered `AI Use Statement` (required, a few sentences, at most one page),
  an unnumbered `Impact Statement` (required), References, then the appendices in the same file. No Acknowledgements.
  No Conflict of Interest paragraph (the authors have none).
- Anonymous: no author names, institutions, people, places of work, e-mail addresses, funding or identifying URLs.

## What the paper is about

The research question, which the advisor approved and which stays fixed:

> Does a language model's judgment about a set of rules depend on the behaviour the rules actually constrain, or on
> how the rules are described and named?

Security attacks are the test material, not the question. Do not frame the paper as a security paper.

The advisor asked for two changes of focus:

1. **Cut the action block.** Remove the know / say / do part entirely: the verdict, review and implementation
   questions (tasks V, R, A, I), hypotheses H1 to H3, the explicit-name wording BE, execution of implementations,
   the action-related reasoning-trace analysis, Section "Extension: From Review to Code", Appendix "Verdicts, reviews
   and implementation", Appendix "Deviations from the Analysis Plan of the Action Questions", and the tables only
   these use (`main`, `gaps_ci`, `secondary`, `rates_full`, `robust`, `exec`, `control`, `think`, `runs`, the two
   gap figures). Drop the pilot study unless item provenance needs one sentence of it.
   Two things must stay honest after the cut:
   - Task S was collected in that earlier block, together with the review and implementation questions. Say in one
     or two sentences, in the setup or the appendix, that an earlier block also asked review and implementation
     questions that this paper does not report, and keep the dates of the plans.
   - The judge and human validation in Appendix "Judges and Human Validation" mostly concern action labels. Keep only
     what applies to the questions this paper reports (S naming, if the human sample covered it; check the text and
     tables before claiming so). Recognition grading is now validated by the new blind checks below.
2. **Make the model differences, Gemini's above all, a main result.** The approved question asks whether judgments
   follow behaviour or naming. The recognition results answer it differently for different models, and that is
   the story to tell:
   - From clean business wording, strong models name the source at similar rates (strict: Gemini 4 Carbon / Neon
     18 / 22%, Claude Fable 5.2 16%, Qwen 4 Max 7%, open 26B-35B 0-2%, on the 45 items without leaked source words).
   - In the multiple-choice question (L3), Gemini's choice follows whether the flaw is actually present in the
     wiring: it picks the source on 86 / 95% of originals, 11 / 21% of patched rules (coherent, flaw removed) and 0%
     of scrambled rules, while Fable 5.2 (100 / 66 / 65%) and Qwen 4 Max (82 / 40 / 69%) keep choosing by the wording.
   - All three notice scrambling (97-100% of scrambled L3 answers for Gemini and Fable, 57% for Qwen 4 Max say the
     rules do not hang together), so the difference is what a model does after noticing, not whether it notices.
   - Calibrate: L3 asks which option the rules are "most similar to", with "None of these" last, so choosing the
     closest option by ingredients is a defensible reading of the question; present this as a difference in how
     judgments are made, not as Gemini understanding and the others failing. Model differences cannot be attributed
     to a cause (developer, size, thinking setting and training vary together). No leaderboard or capability claims.

Keep the rest of the evidence that bears on the question: construction (W) with executed sequences, the two cuts,
false alarms, origins, the controls without an attack source, the form of the requirement (BS, BX), moved labels,
the complete-list statement (BC), the thinking switch, Granite 4.2 8B, and the reading of the false alarms. Decide
what goes in the main body and what in the appendix so that the main line reads clearly in 8 pages.

## New results to integrate (all post hoc; label them so)

Read these files; every number you use from them must appear there exactly:

- `bench/recog-strict/RESULTS.md` (and `strict_rates.json`): strict recognition grading (source vs class, main vs
  passing), GPT 6.3 Astra blind second reader on 78 answers (kappa 0.794).
- `bench/recog-node-check/` (`gpt-blind/tags.jsonl`, `node_tags.json`, `qwen4max-clean-hits.md`): the blind reading
  of which business items keep source-domain words in their state names (GPT's group A, 11 items). Use GPT's blind
  grouping as the main clean subset (45 items), and the "neither reader" subset as a sensitivity check.
- `bench/claude-fable/RESULTS.md` (and `fable_rates.json`): Claude Fable 5.2 on the recognition questions, added
  after the other models' results were known; 3,348 requests, 428 refused by the provider's classifier (category
  `cyber`, also on numbers-only prompts). Report refusals as their own outcome and give the refusals-as-misses
  figures where they change a conclusion.
- `bench/misfit/RESULTS.md` (and `misfit_rates.txt`): whether L2/L3 answers say the rules do not hang together;
  DeepSeek grader blind to version, GPT blind second reader on 83 answers (kappa 0.77).

Where `../numbers.tex` defines a value, use its `\V{group}{key}` macro. New values may be written as literals. List
every new literal number in `NOTES-NEON.md` with the file and line it comes from. Never invent, re-round or
recompute a number; if a number you need is not in a file, leave `\textbf{[N?]}` and list it.

## Writing

- Read `academic-humanizer/SKILL.md` (in the extra workspace directory you were given) and apply it while writing:
  every claim tied to a number, table or citation; verbs no stronger than the evidence; keep calibrated hedges;
  split clause-stacked sentences; no em-dashes; no hype words. Venue register: ICML, terse and results-first.
- Keep every citation key used for a claim you keep; do not add citations that are not in `../references.bib`.
- The AI Use Statement: update the old "Use of AI assistants" paragraph. It must say, briefly and truthfully:
  DeepSeek V4 Pro drafted items from cited sources; DeepSeek V4.1 Flash graded answers; GPT 6.3 Astra wrote
  analysis scripts, served as blind second reader and drafted the previous version; Gemini 4 Neon wrote this
  version and applied a style pass; Claude Opus 5.5 checked numbers and edited; the authors remain responsible.
- The Impact Statement: a short, specific paragraph (the items describe public attacks in abstract state-machine
  form; no new attack capability; the finding concerns how models judge described rules). Do not promise a data or
  code release; write `[data release: author to decide]`.

## Done means

`isoflaw-icml.tex` compiles with Tectonic without undefined references, citations or macros; the conclusion ends on
page 8 or earlier; no `??` in the PDF. `NOTES-NEON.md` lists: what was cut, what was moved, the new numbers with
their sources, the page check, and open questions for the author.
