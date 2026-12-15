# Brief: how pure is the open-naming result, and which models recognise structure?

You are working as a peer on IsoFlaw, a benchmark of 70 short English state-machine rule sets (56 with a documented
attack as their source, 14 ordinary business controls). Each item comes in three wordings: protocol names (PN), business
names (BN) and numbered labels (N), and several structural versions (orig, patched, dangling, decoy, scrambled). The
paper under revision is `paper/icml/isoflaw-icml.tex` (read §5 and Appendix G first). Everything is local; you have full
access to this study folder.

## The question

Task S asks only "What problem is this set of rules essentially dealing with?". On the 45 business-worded items that
your own earlier blind reading did not flag as keeping source-domain words, a strict grader (DeepSeek, source shown to
it; `bench/recog-strict/strict_judge.py`) counts the source named as the answer's main account in 18% of draws for
Gemini 4 Carbon, 22% for Gemini 4 Neon, 16% for Claude Fable 5.2 (12% counting refusals as misses) and 7% for Qwen 4
Max (open 26B-35B models 0-2%). The paper reads this as models naming the source "from business wording". The user
wants this to be clean enough to decide which models actually recognise the structure. I checked Qwen's 7% and found
that 8 of its 10 hit draws come from three items (N03, N19, N26) whose business words echo the source (N26's desk story
is DHCP's offer / request / acknowledge sequence). On the 41 items neither reader flags, the rates are Qwen 1.6, Carbon
12.2, Neon 16.3, Fable 8.1%. Do not take my numbers or my reading on trust: check them.

Purity has two sides: (a) item side: words in the business text that point to the source without the wiring; (b)
answer side: whether the grader's "source, main account" is right, and whether the answer gets there by mapping the
wiring or by association from words.

## Material

- `bench/s-purity/answers.jsonl`: every S answer on the 56 items (4 closed models + 7 open 26B-35B models; BN, N, PN
  originals), with the planned grade, the strict grade and refusals. Built by `bench/s-purity/export_s.py`.
- `bench/s-purity/blind/`: `items.md` (part 1, the 56 business prompts with each source, no answers), `answers.md`
  (part 2, every business-original answer of the four closed models that contains the item's source or class pattern,
  models hidden, random ids), `answers-numbered.md` (same for numbered originals), `snippets.md` (part 3, every other
  business-original answer, only sentences with technical terms), `key.json` (id -> model).
- A words-without-wiring control is running now (`bench/s-purity/s_control.py`): S on business **scrambled** rules
  (same state names and event sentences, destinations scrambled) for Fable, Carbon, Neon, Qwen 4 Max and Claude Opus
  5.5, plus Opus on BN and N originals (Opus had no S before). Answers will appear in `bench/s-purity/results-*.jsonl`
  and grades in `bench/s-purity/{recog,strict}-deepseek-chat.jsonl`. N orig and N scrambled S already exist in the main
  results for the three older closed models (`bench_score.load_results()`, `bench_analyze.build("deepseek-chat")`).
- Other stored results you may use: main study `bench/results*.jsonl` and `bench/scores/`; essence block
  `bench/essence/results*.jsonl` and `bench/essence/data*/` (load with `bench_essence.load_rows`, score with
  `bench_essence.score`); Fable `bench/claude-fable/`; second set `bench/set2/` (`analyze_set2.py`,
  `set2_results.json`); strict grades `bench/recog-strict/`; misfit grades `bench/misfit/`; node readings
  `bench/recog-node-check/` (your earlier blind tags are in `gpt-blind/`, mine in `node_tags.json`); reachability
  `bench_essence.reachable(item, kind)`; item files `bench/items/`.
- Run Python from the study folder with `uv run --frozen python ...` (has httpx and the repo modules).

## What to do

1. Part 1 before opening any answer: for each of the 56 business items, list the words or phrases that echo the
   source's own terms (compare with the source's state names given in `items.md`) or its technical domain, and judge
   whether a security expert could name the source from the words alone, without following the wiring
   (`words_alone`: yes / maybe / no), with a one-line reason. Write `bench/s-purity/gpt/item-cues.jsonl`.
2. Part 2, models hidden: grade every answer in `answers.md` and `answers-numbered.md`: does it name the documented
   source (or the source's own technical setting) as its main account, only in passing, only a general class, or not
   at all; the shortest quote; where the name first appears (fraction of the answer); and its basis: does the answer
   tie specific rules or states to steps of the source (wiring), or does it name the source from the story and words
   (association), or both. Then screen `snippets.md` for answers that name the source in words the patterns missed.
   Write `bench/s-purity/gpt/answer-grades.jsonl`. Only after that, open `key.json`.
3. Recompute S naming per model under tiers of purity you define and defend (at least: all 56, the 45 non-A, items
   where your part-1 judgement is `no`, items both readers call clean). Compare your grades with the strict grader's
   (agreement, kappa, every disagreement listed).
4. When the control is in (check the files; if they are not there yet, write the analysis so it runs later and say so):
   per model and item, separate naming that survives scrambling (words can carry it) from naming that appears only
   when the wiring is intact; use numbered originals as the words-free side. Give item-level tables and per-model
   rates with uncertainty (cluster by item).
5. Use the other stored results where they bear on the same question (for example L1 / L2 / L3 on original, patched
   and scrambled business rules, misfit reports, the reworded L3 question, Opus effort) and analyses you think are
   more informative than mine (item-level models, per-model regressions on cue strength, paired tests). Keep every
   number traceable to a script in `bench/s-purity/gpt/`.
6. Write `bench/s-purity/gpt/RESULTS.md`: what is pure, what is not, which models show naming that depends on the
   wiring and how strong that evidence is, and every place where the paper or my numbers above are wrong. End with a
   short list of claims the paper can safely make.

## Limits

- No new model API calls and no spending (the control run is mine). No connections to the router, cluster or rented
  machines.
- Do not edit the paper, the report or any existing file outside `bench/s-purity/gpt/`. No git commit or push.
- Do not open `会面准备/` or `bench/sshproxy/`. Never print key values from `.env` or `~/.config`.
- Numbers only from your scripts. Say plainly where the data cannot decide.
