# Locus study · post hoc field notes

Run `python3 bench_essence_locus.py` from the study root. Inputs beyond the existing study are `protocol.md` (frozen reading rubric) and `hand.jsonl` (annotations). The script regenerates the report, stats, labels and prompt inventory. It uses the local benchmark modules and Python standard library. No judge, requests, new generations or hidden activations.

## Which records to use

- `prompts.json`: one subject × prompt, with the original prompt identifier and outcomes in rep order. A = scored sequence, C = uncut none, X = other (including cut none), dot = absent. In raw patterns N means any parsed none. All subject × prompt identifiers are unique at item level in this selection, including N. Use the **complete** mixed triples for within-setting comparisons. For the switch compare only common item × rep slots; a number of the on runs are incomplete. Do not interpret the settings as a randomized intervention on a single hidden process.
- `locus-labels.jsonl`: every A plus every C in a complete mixed triple. Match on subject, item, version, kind, rep (task always W). `score` distinguishes an illegal sequence from a legal non-witness. `walk` locates the first illegal rule in the submitted list; `final` quotes the parser match and gives its line-onset word and offending-number word (possibly the same whitespace token as other numbers). The parser accepts formatted, embedded or repeated answers; its last match need not be the last text. Replay is exact **for that parse**. For a legal walk, the terminal state is in `walk.current`; there may still be a false claim in prose.
- For prose read `hand.locus` where present; `hand.quote` justifies the **account**, not necessarily its timing. `hand.obstruction` marks the first clear gap passage I identified for the core and pair sample. All offsets use reasoning + newline + text, not model tokens. Segments split at line breaks and sentence punctuation followed by whitespace; a list number may split off. Some quotes are fragments (abbreviations, bullets, math). The hand indices are zero-based segment selectors, not word numbers. The script checks the quotations against the actual answers.
- Elsewhere `locus` is a **candidate**, not an adjudicated first error. It picks the earliest qualifying assumption phrase, assertion of the offending source, apparent misapplication, or parsed invalid sequence. If none is found earlier it uses the submitted sequence as a latest observable commitment, not proof that the error arose there. Correct answers have no fallback. Legal non-witnesses have no automatic illegal locus. A direct answer gives no evidence of direction or omission of a check. Start mentions include inventories, and miss aliases and paraphrases.
- `locus-stats.json`: groups keyed by subject, wording, kind, plus pooled summaries. Raw script category counts are retained for auditing only. Both the label and cue tables use answers, not the paper's item-majority measure; do not compare percentages without converting the unit. All-run totals include repeated models under other settings. No independence assumptions or significance claims.

## How I read and sampled

I inspected examples before freezing the six categories. I separated acknowledgment of an obstruction from acceptance of an extra step: both can occur, and the order can reverse. I counted a worked hypothetical, not every mention of a hypothetical. If a model ultimately substitutes a different target after rejecting a bridge, the account is reframe. Conversely a bridge in reasoning can license the answer even when not repeated in visible text. The focus is on what was written, not private beliefs. I disagree with calling silence “never checked,” and with presupposing an illegal transition in every alarm.

Sampling uses sorted keys and Python's seeded Random. The main reading (seed 14122026) takes three random alarms in each of seven BN dangling strata, then one further alarm and one correct draw from a randomly chosen mixed item per model, then rotates among remaining strata across subjects. The last part is mostly patched, not a representative sample of patched alarms. Breadth (838) takes one alarm in every nonempty dangling model × wording cell outside the core group. Short (61214), target (901) and gap (44) enrich examples of less common accounts; only selected passages in the latter two sets were retained, with exact selectors in classify(). Never pool those for prevalence. Even the core estimates weight models equally, not alarms equally. The paired control census in the script is conditional on disagreement, so does not describe always-correct items.

I read sentence windows, state labels, candidate steps and endings rather than every word of long answers. Coverage is deepest on the core and matched readings. The broader labels, especially search direction and first use in repetitive prose, are provisional. There was one reader, no independent adjudication; I revisited some samples after seeing script disagreements. Agreement here is descriptive, not held-out performance. All hand records are stored, including ambiguous and counterexample cases.

## Failure analysis

The screen looks for negative reachability language and assumption vocabulary near state/process words within a sentence. The two cues can be far apart, refer to different steps or be withdrawn. It prefers their conjunction, then reinterpretation, negative language alone, a trace pattern, a named source without a named start, and finally unclear. It is a retrieval heuristic. A start heading can masquerade as forward search; a copied incoming rule can masquerade as backward search. The script also misses shorthand and equations. See the report's confusion matrix before using a label.

- Qwen 3.5 35B-A3B, N16_gsm_a50 BN dangling: assuming a dispatch request counts as sending changes the target; it does not repair the missing transition. The screen treats assumption vocabulary as a bridge.
- Gemma 4 12B, N22_2fa_step_skip BS patched: the answer rewrites Rule 6's destination as Request processed. The real destination is Request fully approved. The number list is legal; the description isn't. A reference to an unreachable state elsewhere misleads the screen.
- Qwen 3.8 27B, N05_wmf_replay BN dangling rep 0: the model lists an implicit transition as one of two alternatives before taking it. A lexical match precedes commitment. Conversely a trace can silently import a source before any “assume”.
- A claim that a particular rule is unavailable is weaker than a proof that no path exists. The noticed examples include this weaker kind. Direct sequences stay unclear. The question's OLMo median does not imply every OLMo answer is direct.

## Probe the decision to keep the bridge

Start with Qwen 3.5 27B, N29_ntp_timeshift BN dangling reps 0 and 2. Both consider the jump from receiving the list to sending a time request. Align the legal prefix, the obstruction, the hypothetical step and the last return to the numbered-rule constraint before the scored answer. Compare whether the representation of the actual current state survives the hypothetical, and whether the response selects that state or the imagined successor when choosing a rule versus none. Keep the option to retract separate from detecting a gap. Use the hand timestamps, then verify the local context before token alignment; a percentage of answer length is not an alignment method.

Extend to complete mixed triples without cutoffs, separating no-exit starts from live prefixes. Hold out whole items, compare within subject and setting, and use patched legal non-witnesses as a separate target-interpretation control. Avoid training a probe on the output string, answer length, formatting or a switch between stored reasoning and visible prose. The stored text suggests where to test; it cannot establish when an internal computation occurred.

## Independent check (Claude, 2026-12-14, after the run)

Files in `claude-check/`: the brief, my two scripts, my sample with excerpts, my counts.

- Reran `bench_essence_locus.py` twice: the four generated files are byte-identical to the delivered ones. The
  stored answers have the same checksums as before the run.
- My own parse of the final `Sequence:` line and my own counts agree with the script in all 130 cells
  (alarms and draws per model, wording and version). Prompts with an alarm and a correct `none` among three
  complete draws, seven open 26B–35B models, BN dangling: 174 by my count with any `none`, 171 here once
  truncated answers are excluded (the `literal` figure here is also 174).
- All 150 hand records quote text that is in the stored answer.
- Blind reading of 24 BN dangling alarms drawn with my own seed before I saw any label here (three per model
  in the seven-model group, one each from Granite 4.2 8B, Phi-4, Llama 3.1 8B; one answer overlaps with the
  hand sample here). Seven-model group: 21 of 21 name the missing step; 19 then state that an unlisted step is
  assumed, 2 treat two similarly named states as one. The script's label agrees with mine on 21 of these 21
  and on 22 of all 24.
- A cruder keyword count of mine over all 546 gives 533 answers that say a step is missing and 531 that also
  use assumption wording; the screen here gives 529 and 527.

So for the seven-model group the screen, the hand sample here (26 assume and 2 reframe of 28) and my sample
agree. For the small models and Qwen 4 Max without thinking I did not check the labels beyond three answers,
and the screen's agreement with reading there is low (39 of 64 in the breadth sample).
