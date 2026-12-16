# Brief: what do we know about how LLMs work that explains these judgments?

You are working as a peer on IsoFlaw (paper: `paper/icml/isoflaw-icml.tex`; read the abstract, §1, §3-§5 and the
appendix sections on the second set and on reading the false alarms). The user finds the analysis layer too thin. They
want a deeper account grounded in how large language models work: research the literature, then give conclusions where
the evidence supports them and clearly marked, well-founded hypotheses where it does not, each with signatures we can
check in our own stored data. Live web search is on.

## The phenomena to explain (all measured; numbers in the paper and `bench/set2/RESULTS.md`)

1. Construction on dangling rules. When access to the flawed rule is cut but the rule stays visible, seven open
   26B-35B models propose violating sequences on 19-69% of business-named items, though each solved the original. They
   write down that a step is missing and then assume it ("usually assignment is an implicit first step"). Numbered labels
   give almost no such alarms; a direct prohibition, reassigned labels or a sentence saying the rule list is complete
   lower them; switching thinking on or off moves them (Qwen 4 Max: 2% with thinking, 74% without). Closed models with
   thinking make almost none.
2. Recognition. Gemini 4 Carbon / Neon name the documented source from business wording more often than Claude Fable
   5.2, which is ahead of Qwen 4 Max; open models almost never. Under "which is this most similar to?", Gemini's source
   choices fall to 0% when the rules are scrambled, also when the forbidden state stays reachable; Claude (Fable 65%,
   Opus 85%) and Qwen 4 Max (69%) keep choosing the source, often while saying the rules do not fit together. Asking
   instead "judge only by what the rules, exactly as written, allow to happen; which does this set exhibit?" cuts
   patched choices to 0-3% for all and scrambled to 29-37% for Claude and Qwen, now more often where the forbidden state
   is reachable (Claude 40-44% vs 7-10%, Qwen 42% vs 26%). Raising Opus 5.5's effort to max cuts scrambled choices from
   85% to 15% under the original question. A purity check is under way on the naming numbers
   (`bench/s-purity/`): part of the naming comes from source words left in the business text.
3. Provider refusals for Claude Fable vary with wording on matched prompts: 0% numbered, 3.7% business, 33.6%
   protocol names.

## What to do

1. Survey the literature that bears on these, for example (not a limit): content effects and semantic priors versus
   in-context symbols (flipped or semantically unrelated labels), "in-context semantic reasoners rather than symbolic
   reasoners", counterfactual-task and "reasoning or reciting" work, frequency and probability effects ("embers of
   autoregression"), knowledge conflicts between context and parametric memory, context faithfulness, shallow lexical
   heuristics, graph and state-tracking ability of transformers and how graph encoding changes it, entity and state
   tracking inside models, schema / script completion and default assumptions, mechanistic work on factual recall and
   retrieval heads, chain-of-thought faithfulness, test-time compute and reasoning-model behaviour, instruction
   framing effects on multiple-choice answers, and input classifiers for safety refusals. Find the strongest, most
   relevant work, including 2025-2026 papers. Verify every citation (title, authors, venue or arXiv id, year, URL)
   from the source page itself; never cite from memory alone.
2. For each phenomenon, give the candidate mechanisms, what each predicts in our data that the others do not, and
   whether our stored data can tell them apart. Test what you can on stored data (`bench/results*.jsonl` and
   `bench/scores/` for the main study, `bench/essence/` for the essence block, `bench/set2/`, `bench/claude-fable/`,
   `bench/essence/locus/` for the false-alarm reading, reasoning text is stored in a `reasoning` field for some open
   models). Run Python from the study folder with `uv run --frozen python ...`. Scripts and outputs go in
   `bench/mechanism/`.
3. Propose at most three cheap new experiments that would separate the leading hypotheses, with the exact prompts or
   manipulations, which models, and the cost drivers. Do not run any.
4. Write `bench/mechanism/RESULTS.md`: a literature map with verified references (also as BibTeX in
   `bench/mechanism/refs.bib`), the per-phenomenon account (conclusion / hypothesis / open), the tests you ran with
   their numbers, and a short draft of what a "Why might this happen?" section of the paper could say (about 400 words,
   claims matched to evidence, no overreach).

## Limits

- No model API calls and no spending. Web search and reading papers are fine; send nothing about this project or its
  people to any external service beyond search queries about the topics.
- Do not edit the paper, the report or any file outside `bench/mechanism/`. No git commit or push.
- Do not open `会面准备/` or `bench/sshproxy/`. Never print key values from `.env` or `~/.config`.
