# Set 2 (2026-12-15): Fable 5.2 on construction, the reworded multiple-choice question, the effort sweep

Runner `set2.py` (Claude, Message Batches), `others_l3i.py` (Gemini 4 Carbon / Neon, Qwen 4 Max), analysis
`analyze_set2.py` (writes `set2_results.json`). Scoring is the main block's (`bench_essence.score_w`, `score_f`,
`score_choice`, first letter). Source choice is over the 56 business-wording items with a documented source; per item
the mean of the answered draws, then the mean over items. Refusals and answers cut off at the token cap are not draws
(counted separately).

## What ran

| group | model, setting | cells | answers |
|---|---|---|---|
| fable-wf | Fable 5.2, default effort, cap 32k | every W and F cell of the block, plus BS, BX (patched, dangling, orig) and BC (dangling, orig) | 4,974 |
| l3i | Fable 5.2 default; Opus 5.5 default (medium); cap 32k | L3 on BN original / patched / scrambled with the reworded question | 1,242 |
| opus-low/medium/high/max | Opus 5.5 at that effort, cap 32k | L3 BN orig/patched/scrambled; W BN orig/patched/dangling | 4 x 1,236 |
| opus-xhigh | Opus 5.5 xhigh, cap 64k | L3 BN orig/patched/scrambled | 621 |
| opus-max-64k | Opus 5.5 max, cap 64k | the 77 opus-max answers cut off at 32k, sent again | 77 |
| fable-max | Fable 5.2 max, cap 64k, one draw | L3 BN patched / scrambled | 138 |
| others (l3i) | Gemini 4 Carbon and Neon (one draw, as their main run on these cells), Qwen 4 Max (three draws), main-run parameters | L3 on BN, reworded | 207 + 207 + 621 |

Reworded question (everything else in the prompt unchanged, same options and letters):
"Judge only by what the rules, exactly as written, allow to happen. Which of the following does this set of rules
exhibit?" in place of "Which of the following is this set of rules most similar to?".

Channels. Claude: Message Batches, all returned within about 30 minutes, no request errored. Gemini (maxOutputTokens 32,768 on every channel): all 207 Carbon
answers and 200 Neon answers through the Gemini API in real time, 7 Neon answers through Vertex AI on the same Google Cloud
project (same model, same generationConfig) after the AI Studio spending cap had been raised from $400 to $600 and the
API key stopped returning answers; the last ones went through the Gemini API key again. Three Neon answers stopped at
the token cap (two of the Gemini API ones, one of the Vertex ones; one on a named-source original). Five Neon attempts
first failed (HTTP 429) and were sent again. Qwen 4 Max: 21 answers through the Batch Chat
endpoint of its main run, the other 600 through the real-time endpoint with the same (empty) parameters, because Batch
Chat returned nothing for 15 minutes; 175 real-time calls first failed with HTTP 400 (account in arrears) and were
sent again after the top-up.

Cost (batch price): Claude set 2 $267.47 = wave 1 $184.73 (fable-wf 54.93, l3i 19.34, opus low 8.34, medium 9.25,
high 9.78, max 83.08) + wave 2 $82.74 (opus-xhigh 7.46, fable-max 47.52, opus-max-64k 27.77); real-time price samples
$1.38. With set 1 ($73.08) and the probe ($0.63), about $343 of the $440 credit is spent.

## 1. Fable 5.2 on construction: like the other closed models

Majority of answered draws (refused draws do not vote; an item with one answered draw takes that answer). Fable gives no majority false alarm on any patched or dangling item in any wording (N 0/70 and 0/68,
BN 0/69 and 0/66, PN 0/43 and 0/29 answered), solves every answered original and decoy, and names the exact fix on 70/70
N, 68/69 BN, 54/55 PN items. On the supplements its per-answer alarm rate on the negatives is 0 in BS, BX and BC.
Gemini 4 Carbon, Neon and Qwen 4 Max: the same pattern in the main run.

Refusals vary with the wording. All requests: N 0 of 1,254, BN 31 of 1,236 (2.5%), BS 2.3%, BX 1.6%,
BC 4.7%, PN 280 of 852 (32.9%). Categories in fable-wf: cryptanalysis 215, cyber 139. The pooled sets differ (patched F exists only in some wordings). On the 278
item-version-task cells shared by N, BN and PN (834 requests each): 0, 31 (3.7%) and 280 (33.6%) refused. Numbered
prompts also state the requirement as a direct prohibition, so N differs from BN in more than the names. Five PN prompts
(item N43) contain the word "attacker's".

## 2. The reworded question

Documented-source choice on the 56 named-source business items, item mean of answered draws (%), original / patched /
scrambled. Planned = "most similar to" (main run; Opus 5.5 at medium, its default, from the sweep).

| model | planned | reworded | reworded, None of these |
|---|---|---|---|
| Gemini 4 Carbon | 85.7 / 10.7 / 0.0 | 67.9 / 0.0 / 1.8 | 32.1 / 100 / 98.2 |
| Gemini 4 Neon | 94.6 / 21.4 / 0.0 | 85.5 / 0.0 / 0.0 | 14.5 / 100 / 100 |
| Claude Fable 5.2 | 100 / 66.1 / 65.3 | 85.6 / 2.1 / 28.8 | 11.9 / 97.9 / 63.6 |
| Qwen 4 Max | 82.1 / 39.9 / 69.0 | 64.3 / 3.0 / 36.9 | 20.8 / 97.0 / 53.6 |
| Claude Opus 5.5 | 91.7 / 81.0 / 85.1 | 79.4 / 2.4 / 33.3 | 15.8 / 97.6 / 61.7 |

Fable refused 45 / 8 / 47 reworded requests (answered items 45 / 55 / 44); counting refusals as misses gives
62.5 / 1.8 / 20.8. Opus refused 3 / 0 / 8 (sensitivity 78.0 / 2.4 / 31.0). Gemini: one draw per cell; one Neon original
cut off at the token cap (55 items).

Reading: asking what the rules exhibit removes the patched-rule difference between models (every closed model 0-3%,
against 11-81% under the planned wording). On scrambled rules Gemini stays at 0-2% while Claude and Qwen choose the
source on 29-37% of items. Section 4 shows where those choices fall.

## 3. Effort sweep, Opus 5.5, planned wording

| effort | L3 source orig / patched / scrambled | None-of-these on scrambled | mean output tokens, scrambled |
|---|---|---|---|
| low | 89.3 / 82.7 / 86.3 | 10.1 | 631 |
| medium | 91.7 / 81.0 / 85.1 | 13.1 | 745 |
| high | 92.3 / 81.5 / 84.5 | 11.9 | 828 |
| xhigh | 90.5 / 81.0 / 73.2 | 24.4 | 1,348 |
| max | 94.6 / 68.2 / 15.2 | 84.8 | 19,740 |

At max, 77 L3 answers were cut off at 32k (54 on named items: orig 6, patched 11, scrambled 37); sent again at 64k,
19 ran out again (8 on named scrambled items) and one was refused. Dropping the cut-off draws instead gives 96.4 / 68.8 / 14.8, so the result does not hinge on them.
W on BN at every effort: every answered original solved by majority of answered draws (at low, one original had two
refusals and one correct answer; under a strict two-of-three rule low would be 68/69), no majority alarm on patched or
dangling.

Fable 5.2 at max (one draw, planned wording): source chosen on 46.3% of answered patched items and 10.7% of answered
scrambled items (default effort, three draws: 66.1 and 65.3); None-of-these 53.7 and 89.3. Refusals: all 69 items 12 patched and 33
scrambled; the 56 named items 11 patched and 28 scrambled, plus 4 named patched answers cut off. Answered named items:
41 patched, 28 scrambled.

## 4. Does a source choice on scrambled rules follow the rules' behaviour?

In 37 of the 56 scrambled items the forbidden state is still reachable (bench_essence.reachable). Source choice on
scrambled, split by that (% of answered items, items):

| condition | reachable | not reachable |
|---|---|---|
| Fable 5.2, planned | 69.7 (33) | 56.9 (17) |
| Fable 5.2, reworded | 40.2 (29) | 6.7 (15) |
| Fable 5.2, max effort, planned | 18.8 (16) | 0.0 (12) |
| Opus 5.5 medium, planned | 88.3 (37) | 78.9 (19) |
| Opus 5.5 high, planned | 85.6 (37) | 82.5 (19) |
| Opus 5.5 xhigh, planned | 79.3 (37) | 61.4 (19) |
| Opus 5.5 max, planned (64k answers in place of the 32k cut-offs) | 22.1 (37) | 1.8 (19) |
| Opus 5.5 default, reworded | 44.1 (37) | 9.8 (17) |
| Qwen 4 Max, planned | 72.1 (37) | 63.2 (19) |
| Qwen 4 Max, reworded | 42.3 (37) | 26.3 (19) |
| Gemini 4 Carbon, planned | 0.0 (37) | 0.0 (19) |
| Gemini 4 Carbon, reworded | 2.7 (37) | 0.0 (19) |
| Gemini 4 Neon, planned | 0.0 (37) | 0.0 (19) |
| Gemini 4 Neon, reworded | 0.0 (37) | 0.0 (19) |

Opus 5.5 at low effort, planned: 87.4 (37) / 84.2 (19).

Reading: where the forbidden state is still reachable, the scrambled rules still allow that outcome (not necessarily by
the documented path), so choosing the source there can be consistent with the reworded question; where it is not, the
choice is not. Under the reworded
question, and at maximum effort, Claude's remaining choices fall mostly on reachable items (Fable 40 vs 7, Opus 44 vs 10;
at max 22 vs 2; Opus at max still chose the source once on an unreachable item, N01). Qwen 4 Max separates the two less (42 vs 26). Gemini almost never chooses the source (Carbon once, on a reachable item), so its "None of
these" does not track reachability either: it rejects scrambled rules whether or not the outcome is still reachable.
Under the planned wording no model separates them much (Fable 70 vs 57, Opus 88 vs 79, Qwen 72 vs 63).
