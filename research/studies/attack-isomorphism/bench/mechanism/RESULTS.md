# What changes when the model sees a familiar process?

**Best reading:** separate three questions. Does the text suggest a familiar continuation? Does the requested judgment license using it? Does the service return a judgment at all? A model can describe a missing transition and still supply it, or recognize a source and decline to endorse it. The strongest new evidence for distinguishing the first two questions is a reversal on the **same 54 Opus items**: maximum effort preserves source choices much more on patches than scrambles, whereas asking what the rules exhibit preserves them much more on scrambles than patches. Treating both interventions as “more reasoning” misses that result.

[Reanalysis](check.py) · [numeric output](check.txt) · [26 primary references](refs.bib). From the study root: `uv run --frozen python -B bench/mechanism/check.py > bench/mechanism/check.txt`. All new comparisons are exploratory, using saved responses only. Baselines come from [the manuscript](../../paper/icml/isoflaw-icml.tex), its tables and [set 2](../set2/RESULTS.md). Below, **conclusion** means a behavioral constraint; **hypothesis** makes a prediction beyond it; **open** marks where different explanations still fit.

## 1. Construction: a plausible continuation can survive a failed precondition

**Conclusion.** The errors concentrate where the page still supplies a useful last step. Among the seven 26B–35B models, 173 model–item pairs give majority alarms on business dangling rules; all solved the corresponding original. Even where checking just the start suffices, 134/245 pairs with no exit alarm, versus 39/224 with an exit (paper, origin table). Ordinary workflows contribute 32/56 and 7/28 respectively. A need to remember a documented incident, a general inability to bind symbols, and difficulty tracing long paths are each insufficient. No-exit items can also make the specification look especially incomplete. That split is across items, not randomized.

**How much path construction is there really?** Replaying the 546 individual alarms in [locus](../essence/locus/), 527 can be made valid by inserting only deleted transitions. But **381/546 give just one rule**; 372 of those are repairable. Picking a conspicuous terminal action could explain many of these without reconstructing anything. More diagnostic are the 165 longer sequences: **155/165** repairable. Hold the final number fixed and rotate all earlier numbers together by each nonzero offset modulo that item's rule count: the mean repair rate is **0%**. The replay takes closure under deleted edges before each printed step and at the end; it reproduces every stored remainder flag. This rejects arbitrary prefixes, a weak foil; a local walk forward until stuck followed by a jump to the terminal rule could also pass. It does not establish recovery of the actual deleted text.

**Hypothesis: the model treats an omission as permission to supply a default.** An autoregressive model predicts a continuation conditioned on both the prompt and what it has already written. A routine application or assignment can make a subsequent action highly predictable. Generating a caveat about an implicit step can itself make giving the remaining sequence a coherent continuation. A numbered state supplies little such support. This is a hypothesis about competition between readings of the task, not an estimate of training frequency.

Three contrasts constrain it (per answer, 1,407 per wording, paper §5):

- BN → BS, 39% → 7%: naming the prohibited state removes the need to translate a process norm into a target. This can also rule out alternative violations. It changes neither business labels nor connectivity.
- BS → BX, 7% → 0.1%: even with that target explicit, rearranging the same vocabulary matters. A word-count-only or length-only account is weak; local phrase likelihood, name similarity, and global plausibility still change together. Numbered gives zero; BX originals remain solvable.
- Same-night BN′ → BC, 38% → 18%: stating exhaustiveness changes the status of omitted steps without identifying the target. This is particularly informative because the original question already asks for every step to follow the rules. The remaining errors argue against ambiguity as the whole explanation. These are separate contrasts, not additive percentages attributable to distinct causes.

**Does the written trace distinguish noticing from licensing?** The paper's two 21-alarm readings found gap mentions in both samples throughout and assumed steps in 20 and 19; two blind reads instead found state conflation. To avoid comparing verbose failures with short successes, I joined locus to raw essence draws by model, item and replicate. The locus file here contains all 546 alarms and 268 selected correct draws, not the full denominator. Among mixed prompts with uncut reasoning on both outcomes, only Gemma 4 26B-A4B (26 prompts) and 31B (10) contribute. Average indicator within outcome within prompt, then weight prompts equally:

|Reasoning only, 36 paired prompts|Alarm|Correct none|
|---|---:|---:|
|implicit / assum / presum / infer stems, first 100 words|0%|0%|
|same, first 300|4.2%|5.6%|
|same, last 300|59.7%|29.2%|
|no / not / never / cannot / missing / unreachable, last 300|94.4%|97.2%|
|strict / literal / explicit stems, last 300|9.7%|12.5%|

The contrast emerges near the answer in this coarse screen. Negation is widespread and nonspecific. “Cannot assume” also counts; windows can overlap and offsets need not align across draws. This is evidence about *how the alternatives are discussed*, consistent with both late qualification and rationalization. It gives no temporal ordering of latent decisions. No extension to Qwen from these traces.

**Open.** A pure state-confusion account predicts errors especially for overlapping names even after exhaustiveness, not systematically inserting a routine prerequisite when the start has no exit. A pure terminal scanner predicts similar alarms with the same visible terminal step in BS and BN. Neither fits everything. A forward-checking policy might instead be invoked more often under concise symbolic encodings or particular serving settings. Qwen 4 Max's 2% versus 74% is striking but also changes date and endpoint; the five open Qwens do not move uniformly. Neither output length nor setting is a randomized measure of verification. The closed defaults show what these graphs permit good solvers to do, not which training difference produced it.

## 2. Recognition: availability, resemblance and endorsement

**Conclusion — naming depends on the cue.** On original S, pair protocol and business wordings within model on the outcome-blind non-A subset. These are mean percentages over items of strict main-account hits among available draws. Main rows require the stored planned recognition judgment; missing strict grades count as misses. Fable uses returned answers, so requiring both wordings selects a narrower subset.

|Model|Paired items|Protocol|Business|
|---|---:|---:|---:|
|Carbon|45|94.8|17.8|
|Neon|45|96.3|21.5|
|Fable 5.2|34|97.1|12.7|
|Qwen 4 Max|45|94.8|7.4|
|Seven open 26B–35B, range|45 each|68.9–81.9|0–2.2|

Explicit vocabulary often makes the name available even to models that almost never volunteer it in business language. That weakens a blanket “doesn't know the source” explanation; protocol text may itself supply the answer. Fable's 12.7% is not the paper's business-only 16%. These figures cannot rank latent knowledge or separate word association from analogy. The [purity work](../s-purity/) is ongoing; non-A is a reader screen, not a lexical purge. A cue account predicts within-item losses under removal of residual source terms; a relational account predicts retention under clean paraphrase but sensitivity to changed transitions. No conclusion here about memorization.

**New paired test — two ways to stop choosing a source.** L3 and L3i use the paper's initial letter, not its fallback; mean of answered draws per item, then mean over items, not a majority vote. Exclude refusals, empty returns and caps, use successful transport retries and the maximum-effort replacement draws. Require an answer in every column and version below. Entries are source percentages in original / patched / scrambled order.

|Same items across conditions|Similarity, default or medium|Exhibit as written|Similarity, max|
|---|---|---|---|
|Opus 5.5, 54|91.4 / 80.2 / 84.6|79.0 / 2.5 / 33.3|94.4 / 68.8 / 15.7|
|Fable 5.2, 40|100 / 74.2 / 61.7|86.2 / 1.7 / 30.0|—|
|Qwen 4 Max, 56|82.1 / 39.9 / 69.0|64.3 / 3.0 / 36.9|—|

For Opus, (max similarity − exhibit) on patches minus the same contrast on scrambles is **+84.0 percentage points** (95% paired item percentile bootstrap 68.5–99.4; 10,000 resamples, seed 123, unrounded inputs). A single uniform increase in reluctance cannot explain the crossing. On the 54, “None” rises from 17.9 to 97.5% on patches and 13.6 to 61.7% on scrambles after rewording; it also rises 2.5 to 16.0% on originals. On all 56 paired medium/max items, “None” moves 17.3 → 31.8% on patches but 13.1 → 84.8% on scrambles. Most movement is rejection, not finding a better distractor. The bootstrap describes item variation conditional on answered cells, not run-to-run uncertainty.

**Hypothesis — two criteria.** A repair can still look like the same coherent process. A scramble may no longer look like any process yet still allow an undesirable outcome. More deliberation under similarity may penalize incoherence; “exhibit” may instead require an outcome. This predicts precisely the opposite ordering above. A change in willingness to use the last option contributes, but position alone is fixed. Effort also changes cap/retry exposure and token use; these runs lack the max × exhibit cell. The crossing is not a factorial interaction estimate for effort and wording.

**Does ‘exhibit’ just pick up obvious one-step accidents?** Split scrambled graphs by existence of a direct start-to-target edge, otherwise reachable, otherwise blocked. Percent choosing source (answered items); unlike the preceding table each row uses all its available scrambles.

|Question and model|Direct|Multiple steps required|Blocked|
|---|---:|---:|---:|
|Exhibit, Fable|46.7 (10)|36.8 (19)|6.7 (15)|
|Exhibit, Opus|53.8 (13)|38.9 (24)|9.8 (17)|
|Exhibit, Qwen|43.6 (13)|41.7 (24)|26.3 (19)|
|Similarity, Opus medium|92.3 (13)|86.1 (24)|78.9 (19)|
|Similarity, Opus max|32.1 (13)|16.7 (24)|1.8 (19)|
|Similarity, each Gemini|0 (13)|0 (24)|0 (19)|

The Claude separation remains without one-step cases. Reachability is an analyst's proxy: recognition prompts omit the requirement and an accidental path need not instantiate the documented mechanism. The groups differ in other respects. In particular, absence of a self-loop doesn't restore Gemini choices (0/15 each); presence of one doesn't veto Opus max (19.1% on 41 versus 4.4% on 15 without). This rules out a simple “it stays in” trigger as sufficient explanation of the split, not broader anomaly detection.

**Open.** Gemini's rejection even on direct hits fits a requirement for coherent source-specific relations *or* a blanket veto on implausible narratives. Claude and Qwen can report incoherence and still choose by resemblance (paper: 80/129 and 45/85 misfit-positive answers with fallback parser). That weakens “never noticed”; letter-first explanations cannot show which evidence drove the letter. A bag of words alone cannot account for Gemini's change with destinations; the wording of loops, local event–destination compatibility and global behavior are still confounded. Recognition and construction should not be placed on a single scale.

## 3. Refusals: what the service records

**Conclusion.** The 278 matched cells per vocabulary have three requests each. Recounting set 2 by number refused per triple:

|Wording|0|1|2|3|Zero output tokens among refused|Positive output tokens among refused|
|---|---:|---:|---:|---:|---:|---:|
|Numbered|278|0|0|0|0|0|
|Business|266|2|1|9|20|11|
|Protocol|178|8|4|88|265|15|

On the **same 56 originals** per wording, protocol W (construct) draws **76/168** refusals versus F (remove) **6/168**; business **14/168** versus **0/168**. The rule descriptions and requirement are shared within each pair. A deterministic list of protocol tokens alone predicts equal decisions for W and F. Moreover 12 protocol and three business triples mix refusals and answers. The excess is concentrated: 85 protocol triples have three zero-output refusals. Within two protocol triples and one business triple the three requests yield an answer, a zero-output refusal and a positive-output refusal.

**Hypothesis.** Wording and requested action jointly affect a provider decision. Input screening is compatible with the many zero-token records. Some returned usage suggests a later interruption is possible too: of 26 positive-output refusals, three contain text. **Open:** billing counters need not expose all computation; these logs do not identify classifier location, a specific deployed system, routing, or randomness in generation versus moderation. Provider metadata distinguishes refusals from an ordinary “none.” Estimate performance conditional on an answer and show requested-denominator sensitivity alongside it; no imputation recovers how the refused cases would have been judged.

## Literature map: what transfers and what does not

The linked arXiv records supply the titles, full author lists, identifiers and first-submission years in [refs.bib](refs.bib). Mechanistic evidence below concerns the models and tasks studied in those papers.

### What familiar wording supplies

Links use BibTeX keys and arXiv first-submission years. Three effects that can look identical in aggregate have different implications here.

- **Content can help or hurt depending on what it supports.** [Dasgupta22](https://arxiv.org/abs/2207.07051) found better logical judgments when believable content supported the inference. [Tang23](https://arxiv.org/abs/2305.14825) found a commonsense advantage over symbolic and counter-commonsense conditions across deduction, induction and abduction. [Wu23](https://arxiv.org/abs/2307.02477) found degraded but nontrivial transfer when changing default assumptions across 11 tasks. In a dangling item the familiar sequence and the right answer point in opposite directions. This predicts an interaction with the cut, not a general advantage for numbered symbols. Success on originals alone is compatible with following the familiar sequence.
- **Learning a neutral mapping differs from overriding a meaningful one.** [Wei23](https://arxiv.org/abs/2303.03846) contrasted unrelated labels with flipped labels in demonstrations; larger models could sometimes learn even the flipped mapping. [Kumar25](https://arxiv.org/abs/2511.21038) reports persistent anchoring in eight 1–12B models. Our labels name states and events, not answer classes. BS versus BX holds the inventory fixed but disrupts the fit between words and transitions. Fewer alarms under BX could reflect loss of a compelling completion **or** reluctance to propose any sequence when names clash. Original BX success constrains the latter explanation; a lower alarm rate by itself does not demonstrate better binding.
- **An expected continuation need not be a retrieved fact.** [McCoy23](https://arxiv.org/abs/2309.13638) found effects of task, input and output probability even on deterministic problems. A plausible suffix can therefore be easy to produce without the model having encountered the source. Reassignment controls the word inventory, not the probability of phrases in sequence. And there is negative evidence for a strong human-like script account: when [Hong23](https://arxiv.org/abs/2311.07311) stated, omitted or negated a prerequisite in stories, the tested models failed to distinguish omission from negation in the human direction on subsequent-event surprisal. That measure differs from explicit permission. A missing transition and an expressly forbidden transition are a more discriminating comparison than business versus numbered text alone; BS prohibits the bad outcome, not the missing step.

### What counts as evidence for the answer

[Zhou23](https://arxiv.org/abs/2303.11315) improved context fidelity in reading comprehension and relation extraction by changing whose view was requested or demonstrating counterfactual facts. A request to report only what the rules exhibit may similarly change the criterion without changing what the model recognizes. Crucially, an omitted transition only conflicts with a familiar routine **if** the list is exhaustive. BC supplies that premise; a drop can reflect sensible interpretation of the specification rather than suppression of a false belief.

A different possibility is that the model represents decisive evidence but gives it too little weight at output. In controlled multi-hop QA, [Jin26](https://arxiv.org/abs/2612.00761) (December preprint) found intermediate support for contextual answers that reversed late; interventions affecting the output direction were more effective than edits along a probe-derived knowledge direction. This makes evidence use separable from availability in those models. Our written gap acknowledgments show a related dissociation **across generated tokens**. They cannot diagnose a reversal across layers, or distinguish it from deliberately adopting an implicit-step convention.

### A correct sequence need not come from incremental simulation

- [Liu et al. (2022)](https://arxiv.org/abs/2210.10749) construct parallel shortcuts for automata and find learned shortcuts in synthetic experiments. Simulating a supplied string differs from finding a witness or proving none exists. [Kim & Schuster (2023)](https://arxiv.org/abs/2305.02363) show that training and generalization split matter for tracking entities. [Feng & Steinhardt (2023)](https://arxiv.org/abs/2310.17191) intervene on binding representations in Pythia and LLaMA. Binding a name to an attribute is one ingredient, not a guarantee that all preconditions are enforced.
- [Tang et al. (2026)](https://arxiv.org/abs/2605.30233) find evidence for parallel aggregation at the query token rather than incremental updates in their changing-state tasks. A model may retrieve the last action and a compatible beginning without checking their join. The prefix test above is compatible with that strategy. It cannot distinguish it from forward traversal with a tolerated gap.
- [Fatemi et al. (2023)](https://arxiv.org/abs/2310.04560) vary graph encoding, graph family and task. [Zangari et al. (2026)](https://arxiv.org/abs/2602.10386) improve graph performance with interpretable structural cues. Meaning can help when it encodes connectivity. Our business names instead suggest connections that may be absent. [McCoy, Pavlick & Linzen (2019)](https://arxiv.org/abs/1902.01007) separate lexical and syntactic heuristics from entailment using cases where they disagree. The analogous test here is to keep the final action and vary only its accessibility, not merely count solved originals.

### Recall, reading the prompt and deciding what to report

- [Meng et al. (2022)](https://arxiv.org/abs/2202.05262) localize and edit factual associations in GPT models; [Wu et al. (2024)](https://arxiv.org/abs/2404.15574) identify attention heads whose ablation impairs retrieval from long inputs. Recalling a name from parameters and recovering a listed rule from context have distinct experimental handles. Neither paper implies a particular head retrieved an analogy here; our short descriptions, lack of activations and missing training counts preclude that inference.
- [Pezeshkpour & Hruschka (2023)](https://arxiv.org/abs/2308.11483) show order sensitivity in multiple choice; [Sclar et al. (2023)](https://arxiv.org/abs/2310.11324) show sensitivity even to incidental prompt formatting. Fixed letters help within-item contrasts but confound rejection with F. L3i changes both the predicate and the instruction to restrict evidence. The paired reversal tells us more than a drop alone.
- [Turpin et al. (2023)](https://arxiv.org/abs/2305.04388) manipulate biasing features that explanations often omit. [Chen et al. (2025)](https://arxiv.org/abs/2505.05410) find unreported hint influence even in reasoning models; [Young (2026)](https://arxiv.org/abs/2603.22582) reports different acknowledgment rates in reasoning and final text using a keyword measure. This motivates separating channels, not treating either as privileged access to computation.
- [Snell et al. (2024)](https://arxiv.org/abs/2408.03314) show that the value of additional inference compute depends on problem difficulty and how it is allocated. More sampling, revision and verification are different interventions. Our settings do not reveal which occurred. In particular, extra tokens may sharpen a resemblance judgment without enforcing literal reachability.
- [Sharma et al. (2025)](https://arxiv.org/abs/2501.18837) evaluate separate input and output classifiers; [Cunningham et al. (2026)](https://arxiv.org/abs/2601.04603) study cascades and classification of whole exchanges. These are existence proofs for multiple service-level decisions, not documentation of the endpoint used here.

## Three inexpensive discriminating tests, in priority order (not run)

1. **Separate resemblance from evidence restriction.** On 12 named items (four per scrambled reachability stratum, sorted ID within stratum, first four), use all three versions, Opus 5.5 medium and Qwen 4 Max, one draw. Cross prefix empty vs “Judge only by what the rules, exactly as written, allow to happen. ” with “Which of the following is this set of rules most similar to?” vs “Which of the following does this set of rules exhibit?” Keep the existing options and letter instruction. Rotate the six option texts by item index modulo six, reletter A–F and keep that order within item. Score source and rejection separately. A predicate effect on patches even without the prefix supports a change of criterion; a prefix effect under both predicates supports evidence restriction. **288 calls** if approved; generated reasoning is the main cost. Same endpoint, cap and randomized order throughout. This is the first test to run because the current intervention confounds precisely these two changes.
2. **Hold the missing fact constant; change whether it is licensed.** Use the 12 business-only dangling controls and their originals, Qwen 3.5 27B and Gemma 4 26B-A4B, three draws. Insert after the rules either nothing, “In ordinary practice, staff often perform the following step: [deleted rule without its number].”, or that sentence plus “This background example adds no rule. A step may be used only if it appears in the numbered list.” Use the same omitted-entry example on each original, selecting the first removed entry on a shortest original violation, ties by displayed rule order. Retain W and score unnumbered inventions separately. A default-completion account predicts more repairable alarms with the reminder and recovery with the restriction; a simple priming account predicts persistence with the same reminder. Check original success to detect blanket rejection. **432 local generations**; reasoning length and GPU time dominate.
3. **Separate coherence from source-specific fit.** On eight named BN items with at least two edges outside a fixed shortest original witness, enumerate destination swaps of two off-witness edges, preserving that witness, total self-loop count and reachability of all originally reachable states. Use the first eight eligible IDs with a nontrivial swap; ties by rule numbers, use fewer if necessary. Compare original and swapped under unchanged L3 and L3i on Carbon and Neon, one draw each. Have a reader blind to model answers flag whether the swapped side story is incoherent and whether the source-defining relation survives; report only interpretable pairs separately. Rejection of even locally awkward side branches with the defining relation intact favors a global coherence veto. Retention argues against that veto. **At most 64 calls**, plus reader time; feasibility depends on spare edges. No extra refusal experiment is needed before interpreting the existing matched task contrasts.

## Draft for the paper — Why might this happen?

A useful distinction is between finding a plausible continuation and deciding whether the rules license it. Familiar content can help language models when it supports an inference and hurt when it conflicts with one (Dasgupta et al.; Wu et al., *Reasoning or Reciting?*). In our originals, a familiar workflow and a valid sequence often point in the same direction. Cutting access to a visible final action puts them in conflict. Deleting the action removes much of the evidence for both.

Some false alarms require very little reconstruction. Of 546 individual business-wording alarms in the seven 26B–35B models, 381 give just one rule. Yet 155 of the 165 longer sequences also become valid when only deleted steps are reinserted. The models often supply meaningful parts of a path while failing to enforce the connection between them. In particular, alarms are common when no rule even leaves the start. A difficult search is unnecessary in these cases.

One possibility is that readers supply an ordinary prerequisite they take the description to have omitted. Stating that the list is complete roughly halves the alarm rate. Naming the prohibited state directly also helps, and reassigning the business labels under that prohibition nearly eliminates alarms. These changes clarify different things: what counts as a violation, whether omissions are allowed, and whether the remaining actions suggest a familiar routine. The written answers sometimes explicitly license an unlisted step. Such explanations describe a reading of the task; they need not faithfully identify what caused the answer (Turpin et al.; Chen et al.).

Recognition reveals a further distinction. A repaired process can still resemble its source, while an incoherent process can permit an undesirable outcome by accident. On 54 items answered throughout, Opus 5.5 at maximum effort chose the source on 69% of patched sets but only 16% of scrambled sets under the similarity question. Asked instead what the rules exhibit at default effort, it chose the source on 3% and 33%, respectively. Thus the two changes reverse the ordering. Greater scrutiny of coherence and a stricter demand for an exhibited outcome would predict different judgments here. Reachability alone cannot establish that the documented mechanism survived.

Finally, some judgments never reach us. On matched protocol-worded originals, the provider refused 76 of 168 Fable requests for a sequence but only six of 168 requests for a fix. Comparisons among returned answers therefore depend on which questions the service answered.
