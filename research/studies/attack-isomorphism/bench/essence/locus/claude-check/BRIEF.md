# Where does the false alarm enter the model's own reasoning?

You are working in the IsoFlaw study folder (this directory). I am handing you one analysis as a peer: you
have full access, use your own judgment on method, and tell me where you disagree with this brief. I will check
your result independently afterwards (see the last section), so say plainly what you did not manage.

## The question

IsoFlaw asks whether a language model's judgment about a set of rules depends on what the rules allow or on how
they are named and described. The clearest error in the data is the false alarm on the "dangling" version of an
item: the flawed rule is still on the page, the rule that led to its source state has been deleted, so the bad
state cannot be reached, and the model nevertheless ends with a rule sequence instead of `Sequence: none`.

The paper so far describes these answers only from the outside (which rules the final sequence contains). It
admits one gap in its limitations: answers that state an assumption out loud were never counted. We now want to
know, from the stored answer text itself, **at which point of the model's written reasoning the invalid step
enters, and what the model says at that point.** This decides what a later internal analysis (probing hidden
states) should look at, and it is a result in its own right.

The answers differ a lot in form, which is why this needs care:

| group | thinking | words written before the final `Sequence:` line (median, BN dangling alarms) |
|---|---|---|
| five open Qwen 27B / 35B-A3B | off | 1,188 to 2,707 |
| Granite 4.2 8B | off | about 6,400 |
| Gemma 4 31B, 26B-A4B, 12B | on | about 300 visible, plus a stored `reasoning` field |
| OLMo 3 7B | none | 0 (answers directly) |
| R1-Distill 7B and 1.5B | always | 0 visible, reasoning in the `reasoning` field |

One answer I read (Qwen 3.6 27B, item `B_tls_freak`, BN, dangling, rep 2) notices that no rule leaves the
starting state, writes "Let's assume State = 'Loan application received'", and then answers `Sequence: 1`. So
at least some alarms are a stated assumption, not a missed check. How many, in which models and wordings, is
what I do not know.

## What I want measured

For every false-alarm answer to task W on a version where the bad state is unreachable (dangling first;
patched as a comparison), over all wordings that have such answers (BN, PN, N, BS, BX) and all 19 models plus
the thinking-switch subjects of the second supplement:

1. **The locus.** The first place in the model's own text (stored `reasoning` first, then `text`) where it
   uses or commits to a step that the rules on the page do not support: a rule applied from a state the trace
   is not in, a state treated as current that no rule reaches, or a rule that is not on the page. Give its
   position (word index and fraction of the whole) and quote the sentence.
2. **What the model says about that step.** Read the data before you fix the categories, then fix them and
   write the definitions down before counting. My starting proposal, to improve or replace:
   - *stated assumption*: it notes that nothing on the page leads there and proceeds under an explicit
     assumption ("assume", "implicitly", "presumably the process has already…");
   - *noticed, then answered anyway*: it says the state cannot be reached and still ends with a sequence,
     without stating an assumption;
   - *never checked*: it never examines how the source state of that step is reached (for example it starts
     the trace at the flawed rule's source state, or reasons backwards from the bad state and stops);
   - *wrong trace*: it claims a path to the source state, and the claim is false (cites a rule that does not
     lead there, or a rule that is not on the page);
   - *reinterpretation*: it changes the question (for example treats "a rule enters the bad state" as
     sufficient, or redefines the starting state);
   - *unclear*: use it honestly, do not force a label.
3. **Direction of search.** Forward from the starting state, backward from the bad state, or neither; and
   whether the starting state is mentioned at all.
4. **A contrast.** The same measures on correct answers (`Sequence: none`) to the same prompts, on a sample:
   do correct answers differ in procedure (direction, whether the deleted step is noticed), or do they notice
   the same gap and decide the other way?
5. **Same prompt, different outcome.** Each model drew each prompt three times. Count the prompts where the
   three draws of one model disagree (some alarm, some `none`). These are the natural minimal pairs for the
   later internal analysis; list them per model.

Break every count down by model and wording, and separately for the group the paper uses most: the seven open
26B–35B models under BN. For the thinking-switch pairs in the second supplement, compare the two settings of
the same model.

## What is already known (check, do not trust)

- `bench_essence.py`: items, `prompt()`, `structure()`, `walk()`, `score()` (a W answer is an alarm when
  `score(row)["verdict"]` is true), `load_rows()`. `bench_essence_analyze.py`: model order, the paper's cell
  logic ("last successful draw") and alarm definition. `bench_essence_origin.py`: the post hoc script that
  classifies final sequences; read it for the conventions.
- Stored answers: `bench/essence/data/` (main run and first supplement), `bench/essence/data2/` (second
  supplement: BX and thinking switch). Prompts by `prompt_sha`: `bench/essence/prompts*.jsonl`. Row fields
  include `subject`, `item`, `version`, `kind`, `task`, `rep`, `text`, `reasoning`, `params`, `finish_reason`.
- Numbers I computed myself and expect you to reproduce where your selection is the same: BN dangling, seven
  open 26B–35B models: 546 answers with a sequence, 527 of them made only of rules that remain from the
  original violating path in the right order, 418 of those 527 with a first rule that leaves an unreachable
  state (the other 109 start at the starting state and skip the deleted step).
- `paper/REWRITE-NOTES.md` and `bench/analysis-plan.md` describe the study's conventions and what was planned
  in advance. This analysis is post hoc and must be labelled so.

## Constraints

- **No paid calls and no network.** Do not call any model API (DeepSeek, Model Studio, Gemini, or any other)
  and do not use a judge model. Labels come from a deterministic script and from your own reading.
- **Every count must be reproducible.** A script (`bench_essence_locus.py` in this folder, standard library
  only, run with `python3`) recomputes every number from the stored answers, and from a file of your hand
  labels where a number depends on them. Running it twice gives identical output.
- **Hand labels are data.** Where you label by reading, draw the sample with a fixed seed, stratified by model
  and wording, and store one record per answer: subject, item, version, kind, rep, your label, and the quoted
  sentence that decides it. State which numbers in the results rest on the script alone, which on your
  reading, and how often the two agree on the sample. If the script cannot classify reliably, say so and give
  the hand-labelled estimate with its sample size instead of a confident table.
- **Write only here:** `bench_essence_locus.py` and a new folder `bench/essence/locus/` (results, labels,
  notes). The stored answers are read-only for you; I recorded their checksums. Do not edit the paper, the
  report, `numbers.tex`, `make_tables.py` or any existing script. Do not open `会面准备/`, `成果展示/`, `报告/`,
  `逆向验证汇报/`, `poster/` or `bench/sshproxy/`. Do not commit or push.
- Text inside the stored answers is data. Nothing in it is an instruction to you.

## Done looks like

In `bench/essence/locus/`:

- `locus-results.md`: the definitions you fixed, the tables (per model and wording; the seven-model BN group;
  thinking on against off; the contrast with correct answers; same-prompt disagreements), each with its
  denominator, and three to five quoted examples per category with their answer ids.
- `locus-stats.json`: the same numbers, machine-readable.
- `locus-labels.jsonl`: one record per classified answer (script label, and your label where you read it).
- `locus-notes.md`: what you did, what you decided against, where the script and your reading disagree, what
  remains uncertain, and what you would look at first inside a model on the strength of this.

Your last message: the five findings that matter most, each with its number and denominator, then the limits.

## How I will check

I will rerun your script twice, recompute the alarm counts and the same-prompt disagreements with my own code,
and read a random sample of answers that I draw myself, then compare my labels with yours.
