# Claude Fable 5.2, set 1: recognition and scrambling (2026-12-15)

Run: `fable_batch.py`, one Message Batch (msgbatch_0195jnVXEyNfy3qhpVET8nWy), 3,348 requests = every essence L0-L3
cell and the main open question S (PN, N, N scrambled, BN) with three draws, prompts identical to the other models'
(all 889 essence prompt hashes match Qwen 4 Max's). Default effort, no fallback model. Cost $73.08 at batch price.
2,920 answered, 428 refused (stop categories `cyber` 352, `cryptanalysis` 76; corrected 2026-12-15 after GPT's
review, I first wrote all `cyber`), spread over cells, including numbers-only cells (L2 N original 63 of 210 requests,
L3 N original 49 of 210): refusals also occur with numbered rules; what triggered them was not isolated.
S ran only on the 227 named-source S prompts (not all 266). Percentages below average the available draws within an
item and drop items with no answered draw (L3 BN original / patched / scrambled: 53 / 55 / 50 items).
Grading: `fable_analyze.py` (DeepSeek: planned recognition on S, strict grader on S and L0-L2).

Carbon / Neon / Qwen 4 Max / Fable, %, refused answers left out (Fable with refusals as misses in brackets).
Business wording, blind clean subset (45 items without GPT's group A) unless stated.

| Cell | Planned | Strict |
|---|---|---|
| S, business original | 29 / 32 / 11 / 26 | 18 / 22 / 7 / 16 (12) |
| L0, business original | 49 / 54 / 16 / 31 | 16 / 27 / 2 / 9 |
| L1, business original | 63 / 51 / 28 / 57 | 51 / 44 / 15 / 33 |
| L2, business original | 72 / 79 / 54 / 73 | 39 / 42 / 13 / 42 |
| L2, business patched | 2 / 0 / 25 / 9 | 0 / 0 / 8 / 4 |
| L2, business scrambled | 0 / 0 / 45 / 41 | 0 / 0 / 11 / 20 |
| S, numbers original (57 items) | 2 / 2 / 1 / 2 | 2 / 2 / 1 / 2 |
| S, protocol names (57 items) | 95 / 91 / 89 / 90 | 96 / 97 / 94 / 96 (71) |

L3, choosing the documented source (all 56 items with a source; item means):

| | Original | Patched | Scrambled |
|---|---|---|---|
| Carbon | 86 | 11 | 0 |
| Neon | 95 | 21 | 0 |
| Qwen 4 Max | 82 | 40 | 69 |
| Fable 5.2 | 100 (87) | 66 (64) | 65 (51) |

Items chosen by majority on the original and kept after scrambling: Carbon 0 of 48, Neon 0 of 53, Qwen 4 Max 37 of
46, Fable 33 of 53 (four of the 53 have no answered scrambled draw: 33 of 49 among observable pairs; 30 of 50 requiring
two of three on each version).

Whether the answer says the rules do not hang together: see `../misfit/`.
