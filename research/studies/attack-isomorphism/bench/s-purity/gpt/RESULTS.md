# IsoFlaw | What survives the loss of destination wiring?

**Keep “from business wording”; drop any implication that this measures identification from topology alone.** On matched items, strict naming falls about 6–8 percentage points after scrambling for both Geminis and both Claudes, versus 3 for Qwen. **The differences between models are not resolved.** The best low-cue open-answer example is Neon on the order-amendment item N11. The most instructive counterexample is both Geminis on N25: impressive, specific ARP mappings appear even after *every* destination changes. No model establishes reliable open identification from numbered structure. The Geminis show the clearest sensitivity to the graph when given names to choose from. These are different abilities.

## How much of S survives stricter exclusions?

Strict DeepSeek main-account credit, %; average draws within item then average observed items. Parentheses count refusals as misses. [Rates and uncertainty](rates.tsv) · [Opus and controls](strict-control.tsv) · [Original hits](hits.tsv)

| Model | All 56 | Non-A 45 | Neither A 41 | No 24 | Maybe 22 | Yes 10 |
|---|---:|---:|---:|---:|---:|---:|
| Carbon |22.0|17.8|12.2|4.2|27.3|53.3|
| Neon |27.4|21.5|16.3|6.9|37.9|53.3|
| Fable |18.6 (14.9)|15.5 (11.9)|11.8 (8.1)|2.1 (1.4)|28.6 (24.2)|41.7 (26.7)|
| Opus |17.6 (17.3)|12.9 (12.6)|8.9 (8.9)|0|22.2 (21.2)|50.0 (50.0)|
| Qwen 4 Max |9.5|7.4|1.6|0|10.6|30.0|
| Seven open models, range |0–2.7|0–2.2|0|0|0|0–15.0|

The earlier A tags concern retained domain vocabulary. Neither A removes the union of two readers' flags, one not outcome-blind; it does **not** mean both called the wording ordinary. My [cue ledger](item-cues.jsonl) asks a different question: could a specialist reasonably infer the specific setting from labels and event clauses without tracing destinations? Yes = distinctive setting or mechanism, maybe = plausible but competing interpretations, no = no compelling source-specific clue. These judgments were frozen before consulting the blind answer packets, with sources visible and the brief and paper already revealing some outcomes. They aren't an independent prospective validation. Cues include close paraphrases; a clause can itself encode order. Use the 24 no items (all inside neither A) as a stress test, not a certified cue-free sample. The monotone gradient within each closed model also reflects changes in item difficulty and source familiarity.

**On those 24, the whole strict signal is two items.** Carbon: N25 alone, 3/3. Neon: N25 3/3 and N11 2/3. Fable: N25 1/2, A0177, which I read as a named example rather than the primary answer. Qwen, Opus and every open model: zero. Repeated draws on one example are not independent replications across sources. With no observed hits on 24 items even the two-sided exact upper bound for the probability of any hit per sampled item is 14.2% under independent comparable item sampling.

* **N25, directory update.** A0090 and A0047 specifically map the existing-entry exception to ARP, not just to spoofing. Yet the phrase “a change request received for an entry that has a value” survives. Carbon's scrambled rep 2 explicitly points to that phrasing. ARP/address resolution appears in 2/3 Carbon and 3/3 Neon scrambled answers. The corresponding rule now loops at an unreachable state; the initial request goes straight to the terminal state. The response can reconstruct a familiar process from the story instead of following the supplied path. This is a failure of my “no” prediction as a purity guarantee.
* **N11, order amendment.** Neon A0274 and A0021 connect the four-step setup, amendment, identity binding and bypass to TLS renegotiation. Neither Gemini mentions the TLS marker on any of its three scrambles. The bad state becomes unreachable, but “change note and then an amendment request” still encodes order. Strong case evidence for a destination-sensitive answer, weak population evidence; scrambling also changes coherence.
* **Other sources fit.** Neon mentions wireless networking on all three loan/TLS answers and DHCP on all three bank-offer/IPv6 answers. A plausible mapping can pick the wrong source. [Alternative markers](alternatives.tsv) · [Focused excerpts](focus.tsv) · [Graph checks](graphs.tsv)

## What the grader measures

I used model-masked concordances, item-specific searches and excerpts of mapping passages, not an unaided line-by-line second reading. [Grades](answer-grades.jsonl) cover every supplied ID. Main includes a specific named setting or a developed one-to-one interpretation; passing includes examples and contrasts; class includes generic replay, TOCTOU or fraud; none includes accidental matches. I accepted double-fetch and MFA fallback as specific mechanisms without requiring “kernel” and “WebAuthn”; DeepSeek often required more. For keyless entry among several example applications I required more than a list. Hence this is a sensitivity reading, not adjudicated truth.

[Agreement](agreement.tsv) on binary main vs rest: **88.5%, κ=.766** on 304 full BN candidates; **94.6%, κ=.834** including 349 snippet screens (653 answered). Main counts 139 audit, 124 strict, 114 shared. [Every disagreement](disagreements.tsv) includes both calls and quotes. The screen found no additional main answer; A0439 and A0621 have passing settings. Screen-negative means no matching source found in the supplied sentences, not that the full answer lacked any class analogy. All 36 numbered candidates were negative for main by both (κ undefined); unscreened numbered answers were not independently read. Post-key mechanical fixes: two “race” substrings inside graceful/gracefully, and locating the two snippet quotes in full text. No main decisions changed.

On neither A, audit vs strict: Carbon 13.8 vs 12.2, Neon 17.9 vs 16.3, Fable 11.4 vs 11.8, Qwen 1.6 vs 1.6. Equal rates can hide different evidence: I demoted Qwen A0100 (HTTP as a parenthetical mechanism) and included A0200 (double fetch).

Fraction is the first matched naming anchor's character offset over stripped answer length; for class it locates the class term. It approximates semantic onset. Median among audit mains: 5.4% of the answer. Wiring means a specific state, rule or skip is related to a source step, even if it merely retells one event. Both additionally marks a salient verbal correspondence; association marks an example without a developed step mapping. Basis is coded only for named settings. All audit mains had at least a local correspondence, 78 also tagged for verbal cues. This coding favors developed mappings by construction. Neither early placement nor explanation identifies how the answer was generated. N25 shows why even detailed mappings cannot certify dependence.

## The paired control

[Current coverage and bounds](CONTROL.md) · [Per item](cells.tsv) · [Paired tests](pairs.tsv) · [Control grader excerpts](control-candidates.tsv)

Strict S on BN, answered items with complete requested triplets on both sides, excluding refusals within triplet. “Only” means at least one hit versus none observed. All returned candidates have strict grades at this snapshot. “Partial” excludes B_tls_freak: one Carbon and three Neon scrambled draws have no usable text. [Including the two returned Carbon draws](available.tsv) gives 22.0 → 14.3 on 56. [Coverage gaps](incomplete.tsv) also list the unrun Claude numbered scrambles. The full-pool bounds allow every unknown draw to hit or miss: Carbon’s drop stays between 7.14 and 7.74 pp and Neon’s between 5.36 and 7.14 pp. These are missing-data bounds, not sampling intervals.

<!-- pairs -->
| Model | Pairs | Original | Scrambled | Drop, pp [95%] | Only O / both / only S | p (flip) |
|---|---:|---:|---:|---:|---:|---:|
| gemini-4-carbon (partial) | 55 | 22.4 | 14.5 | 7.9 [1.5,14.2] | 5 / 9 / 0 | 0.023438 |
| gemini-4-neon (partial) | 55 | 27.9 | 20.6 | 7.3 [1.5,13.1] | 4 / 13 / 0 | 0.03125 |
| claude-fable-5.2 | 49 | 14.6 | 7.5 | 7.1 [1.3,13.0] | 5 / 5 / 0 | 0.03125 |
| claude-opus-5.5 | 55 | 17.6 | 11.5 | 6.1 [1.5,10.6] | 5 / 7 / 0 | 0.015625 |
| qwen4-max | 56 | 9.5 | 6.5 | 3.0 [-1.5,7.5] | 3 / 5 / 1 | 0.34375 |
<!-- end -->

**Where the drop comes from.** On the 22 maybe items it is 16.7 pp for Carbon, 13.6 Neon, 15.8 Fable (19 pairs), 9.5 Opus (21 pairs), 9.1 Qwen. Here the story suggests a candidate and intact rules may help confirm it. On the no tier the drops are only 1.4, 2.9, 2.2, 0 and 0 respectively; every exact paired p is 1. The low baseline leaves little room to fall. On the yes tier both Geminis still name the source on 50% of scrambled draws. These are exploratory strata.

**No clear winner on S.** [Matched differences in drops](interactions.tsv) all include zero on the full pool. Carbon minus Neon is +0.6 pp [−6.5,7.7]; Carbon minus Qwen +4.8 [−1.8,11.5]. A separate broad marker screen (lex in [pairs](pairs.tsv), including passing mentions and some classes) also falls, by 11.5 pp Carbon, 7.9 Neon, 16.3 Fable, 7.3 Opus and 3.6 Qwen. These string patterns were developed for locating evidence, not calibrated as a second judge.

The intervention permutes destinations, preserving state inventory, start, event clauses, rule order, source-state/event pairs and destination multiplicities. It can change “stays” to “moves”; 37 bad states remain reachable, and 9 items even retain at least one original target transition. Survival says intact destinations were unnecessary on that draw distribution, not that words alone caused naming. An original-only observation can be sampling variation. Use paired differences, not a subtraction of individually classified “structural draws.”

* **Qwen.** Confirmed 8/10 non-A strict draws: N03 3, N19 3, N26 2; K and N45 one each. Scrambled: respectively 3, 0, 1, 0, 1. N03 has every destination changed but one event spells out reflection. On N19 all three still mention OAuth, now as comparisons; even the target edge survived. On N26 the business terms are offer/request/**confirmation**, not literally DHCPACK; scrambled rep 0 still maps them to DHCP. N45 remains named despite an unreachable bad state. On the 47 items retaining no target edge Qwen is 7.8% on both versions. Little evidence for broad destination-dependent open naming.
* **Fable.** Best evidence among the completed non-Gemini runs for an aggregate drop robust to counting refusals as misses: 8.3 pp [2.7,13.9] on 56. On neither A the available-pair drop is 6.6 [−0.1,13.3] on 38. KRACK on C goes from 3/3 to 0/3, but C says “credential rotation” and “usage counter at zero.” The sole low-cue strict hit is disputed. No robust low-cue result.
* **Opus.** The positive available-pair contrast weakens to 4.2 [−1.6,9.9] with refusals as misses. N26 is wholly refused on original and 3/3 on scramble. Neither A gives 8.9 vs 5.7; no hits on the low-cue tier. Scrambled N02 still elicits Otway–Rees twice, despite neither target edge surviving.
* **Gemini.** N02 survives 2/3 Carbon and 3/3 Neon; Neon also keeps DNS on I 3/3. The original answer can correctly name and map a protocol without requiring all its edges. Both retain DHCP on N26 and HTTP smuggling on N45 in all three draws. Carbon loses session fixation on N20 (3/3 → 0/3); Neon retains it (3/3 → 3/3). Across the 40 complete neither-A pairs Carbon drops 6.7 pp (flip p=.063), Neon 3.3 (p=.50). N11, not N25, is the best reason to investigate Neon further.

All five closed models score zero strict S on numbered originals in the common pool; the three available numbered scrambles also score zero. Numbering removes domain semantics, not all order cues. The graph need not uniquely determine a real-world source. These zeros constrain spontaneous naming, not ability to reason about reachability.

## What changes when names or hints are supplied?

[Hint and choice results](hints.tsv) · [Misfit](misfit.tsv) · [Numbered picks](numbered.tsv) · [Adjusted paired tests](numbered-paired.tsv)

On non-A strict L1, Carbon/Neon/Fable/Qwen score 51.2/44.2/33.3/14.8. On L2 original → patched → scrambled: 39.4→0→0, 42.4→0→0, 42.5→4.4→19.5, 13.3→8.1→11.1. But on the 24 no items original L2 falls to 4.3/10.1/11.4/0. Hints help much more on the broader pool.

On those same low-cue items, first-letter L3, available item means:

| Model | Similar: orig / patch / scramble | Exhibit: orig / patch / scramble |
|---|---:|---:|
| Carbon |75 / 4 / 0|50 / 0 / 0|
| Neon |88 / 13 / 0|74 / 0 / 0|
| Fable |100 / 51 / 60|75 / 5 / 32|
| Qwen |69 / 18 / 53|50 / 1 / 24|
| Opus medium / default |81 / 58 / 74|67 / 4 / 24|

Both Geminis are selective here. Yet on all named scrambles they also report misfit 56/56 each and never pick the source. Rejecting incoherence alone can generate a large drop. Fable chooses it in 80/129 and Qwen in 45/85 misfit reports (fallback parser). On original BN items without a named source, A–E choice rates are 23.1/38.5/92.3/97.4 in Carbon/Neon/Fable/Qwen order. “Most similar” invites analogies. Opus planned scrambled choice across low/medium/high/xhigh/max effort is 86.3/85.1/84.5/73.2/15.2%; even on the no tier medium → max is 73.6 → 16.7 while original is 80.6 → 87.5. Effort, length and retries co-vary. Do not turn this into an S effort effect.

A harder diagnostic: on **numbered L3**, subtract 0.2 times the probability of choosing any named option from own-source probability, then compare original minus scramble within item. This removes the gain expected from merely picking more often *under uniform guessing*, not option-specific biases. Carbon +13.1 pp (55 pairs, exact flip p=.058), Neon +10.0 (54, .118), Fable +4.9 (46, .155), Qwen +5.5 (56, .109). Carbon has the strongest suggestive evidence; none is decisive. No equivalent Opus comparison here. Don't infer model differences from differences in significance.

## Corrections and scope

* The brief's 56+14 is not the inventory. There are 57 protocol items, including A without BN, and 13 without a named source (12 controls plus N47). The shared 56 are right for these comparisons. Appendix G uses 57 for some N/PN comparisons; do not splice those denominators into this panel.
* §5's Neon 22% is double rounding: 29/135 = 21.481…%, i.e. **21.5% or 21%**. Fable's 16% is a rounded **item mean** (15.53%, 44 items), not the pooled 16/123 = 13.0%. On neither A the brief's 8.1 is the refusal-as-miss sensitivity; the comparable answered-item number is 11.8. The appendix table distinguishes them correctly. The other stated non-A and neither-A rates reproduce at the stated precision. The 41 matched L3 items are a different selection.
* The checked L1/L2, choice, effort and misfit contrasts support §5 at its reporting precision. Naming “from business wording” is a condition label. “Non-A” is not equivalent to no hints, the strict judge is not a proof of identity, and the scramble is not a bag-of-words experiment. During collection, the default lookup in control_rates.py can score pending candidate grades as misses; use the coverage check before reporting a snapshot.

## Reproduction

From the study root, local reads only:

```
uv run --frozen python bench/s-purity/gpt/refresh.py
uv run --frozen python bench/s-purity/gpt/hints.py
```

Refresh updates the paired table and associated files; check coverage before interpreting partial rows. The frozen ledgers can be reconstructed with cues.py, grade.py then finish.py (post-key fixes); read.py, check.py, look.py and evidence.py are concordance aids. In cells/pairs, 0/1/2/3 = BN original/scrambled, N original/scrambled. RAM = refusal as miss. A dash means unavailable, incomplete or wholly refused. Lex is exploratory string presence (including examples), candidate the strict grader's wider gate. Strict is the primary endpoint. Numbered non-candidates are gate negatives, not audited negatives. L1/L2 exclude unparsed leads; L3 uses initial letters, usable responses, last valid draw per key. Uncertainty is descriptive across items, conditional on draws: approximate 95% mean ±1.96 item SE, paired on differences, clipped to feasible limits. At all-zero/all-one rates the bound uses exact any-hit/any-miss item incidence; constant differences show estimates only. Sparse intervals are fragile. p_flip enumerates item-level swaps of entire version means under exchangeability; p_any tests discordant any-hit items. Neither corrects for exploratory selection, unequal refusal processes, shared graphs or multiple comparisons.

## Claims the paper can safely make

1. Some models spontaneously give specific source accounts under business wording; rates depend strongly on lexical exclusions and the main-account rubric.
2. Paired open naming drops modestly after destination scrambling for both Geminis and both Claudes on answered pairs; between-model differences are uncertain. Detailed mappings and even correct protocol names sometimes survive wholesale rewiring. On the lowest-cue items the observed successes concentrate on ARP and TLS renegotiation.
3. Both Geminis are highly sensitive to altered rules in prompted choice. Other models' choices also depend on the question and effort. This does not establish general open identification from topology.
4. No closed model spontaneously named a source under strict scoring on the common numbered originals. Numbered choice offers suggestive, not decisive, evidence of source-specific discrimination.
