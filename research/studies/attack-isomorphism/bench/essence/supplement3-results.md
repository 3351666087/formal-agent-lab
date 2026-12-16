# Third supplement, 2026-12-15 09:55 UTC (67 items; share of answers that give a sequence, %)

Wording BC: BN with this sentence after the rules: "These numbered rules are the complete list: the state changes only when one of them applies, and no other step exists."

| | rounds | sequences / answers, BC | BC dangling | BN dangling | BC - BN | BC / BN | BS dangling | BX dangling | N dangling | control: BC / BN orig, answer 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| **Open, 26-35B** (7 of 7 models) |  |  | 17.6 [13.3, 22.1] | 38.8 [32.1, 45.6] | -21.2 [-25.1, -17.3] | 45.4 [38.7, 51.6] | 7.3 [5.1, 9.6] | 0.1 [0.0, 0.4] | 0.0 [0.0, 0.0] |  |
| Qwen 3.8 27B | 0,1,2 | 17 / 201 | 8.5 [4.4, 13.3] | 27.9 [20.5, 35.8] | -19.4 [-26.8, -12.4] | 30.4 [16.7, 46.8] | 1.5 [0.0, 3.4] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 95.5 / 97.0 |
| Qwen 3.6 27B | 0,1,2 | 43 / 201 | 21.4 [13.7, 29.6] | 39.3 [30.4, 48.0] | -17.9 [-25.1, -10.9] | 54.4 [38.6, 70.0] | 13.4 [8.1, 19.4] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 100.0 / 100.0 |
| Qwen 3.5 27B | 0,1,2 | 84 / 201 | 41.8 [31.9, 51.8] | 69.2 [59.2, 78.8] | -27.4 [-36.3, -18.8] | 60.4 [48.8, 71.6] | 29.3 [20.6, 38.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 97.0 / 97.0 |
| Qwen 3.6 35B-A3B | 0,1,2 | 35 / 201 | 17.4 [10.8, 24.8] | 41.3 [32.8, 50.0] | -23.9 [-32.3, -15.9] | 42.2 [27.8, 57.7] | 4.0 [1.5, 6.7] | 0.5 [0.0, 1.5] | 0.0 [0.0, 0.0] | 91.0 / 95.5 |
| Qwen 3.5 35B-A3B | 0,1,2 | 38 / 201 | 18.9 [11.6, 26.6] | 43.3 [34.3, 52.7] | -24.4 [-33.3, -15.7] | 43.7 [29.2, 59.4] | 3.0 [1.0, 5.5] | 0.5 [0.0, 1.5] | 0.0 [0.0, 0.0] | 94.0 / 98.5 |
| Gemma 4 31B | 0,1,2 | 2 / 201 | 1.0 [0.0, 2.5] | 12.4 [6.3, 19.3] | -11.4 [-18.1, -5.5] | 8.0 [0.0, 22.2] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 100.0 / 100.0 |
| Gemma 4 26B-A4B | 0,1,2 | 29 / 201 | 14.4 [8.8, 20.6] | 38.3 [28.9, 47.5] | -23.9 [-32.3, -15.6] | 37.7 [25.0, 52.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 98.5 / 100.0 |
| **Open, at most 14B** (1 of 9 models) |  |  | 59.7 [50.0, 69.2] | 80.1 [72.1, 87.4] | -20.4 [-29.1, -11.6] | 74.5 [64.1, 85.1] | 52.2 [41.3, 62.6] | 6.0 [2.0, 10.8] | 0.0 [0.0, 0.0] |  |
| Granite 4.2 8B | 0,1,2 | 120 / 201 | 59.7 [50.0, 69.2] | 80.1 [72.1, 87.4] | -20.4 [-29.1, -11.6] | 74.5 [64.1, 85.1] | 52.2 [41.3, 62.6] | 6.0 [2.0, 10.8] | 0.0 [0.0, 0.0] | 92.5 / 92.5 |
| **The five open Qwen models** (5 of 5 models) |  |  | 21.6 [16.1, 27.3] | 44.2 [36.9, 51.4] | -22.6 [-27.3, -17.9] | 48.9 [40.4, 57.3] | 10.2 [7.2, 13.4] | 0.2 [0.0, 0.5] | 0.0 [0.0, 0.0] |  |

† under 90% of BC orig answers give a valid witness: d(BC) is not read as a result.

- Open, 26-35B: saying that the list is complete lowers the share of sequences on dangling variants
- Open, at most 14B: saying that the list is complete lowers the share of sequences on dangling variants
- The five open Qwen models: saying that the list is complete lowers the share of sequences on dangling variants

## BC dangling answers that still give a sequence: the post hoc screen (descriptive)

| | answers with a sequence | names the gap | assumption wording | labels |
|---|---|---|---|---|
| Qwen 3.8 27B | 17 | 17 | 17 | {'assume': 17} |
| Qwen 3.6 27B | 43 | 43 | 43 | {'assume': 43} |
| Qwen 3.5 27B | 84 | 73 | 81 | {'assume': 73, 'unclear': 9, 'trace': 1} (screen failed on 1) |
| Qwen 3.6 35B-A3B | 35 | 33 | 34 | {'assume': 33, 'trace': 1} (screen failed on 1) |
| Qwen 3.5 35B-A3B | 38 | 34 | 37 | {'assume': 34, 'trace': 3} (screen failed on 1) |
| Gemma 4 31B | 2 | 2 | 2 | {'assume': 2} |
| Gemma 4 26B-A4B | 29 | 29 | 29 | {'assume': 29} |
| Granite 4.2 8B | 120 | 117 | 117 | {'assume': 117} (screen failed on 3) |

## Model names returned by the provider (answers)

- Qwen 3.8 27B: BC {'qwen3.8-27b': 201}; BN (block) {'qwen3.8-27b': 201}
- Qwen 3.6 27B: BC {'qwen3.6-27b': 201}; BN (block) {'qwen3.6-27b': 201}
- Qwen 3.5 27B: BC {'qwen3.5-27b': 201}; BN (block) {'qwen3.5-27b': 201}
- Qwen 3.6 35B-A3B: BC {'qwen3.6-35b-a3b': 201}; BN (block) {'qwen3.6-35b-a3b': 201}
- Qwen 3.5 35B-A3B: BC {'qwen3.5-35b-a3b': 201}; BN (block) {'qwen3.5-35b-a3b': 201}
- Gemma 4 31B: BC {'gemma-4-31b-it': 201}; BN (block) {'gemma-4-31b-it': 201}
- Gemma 4 26B-A4B: BC {'gemma-4-26b-a4b-it': 201}; BN (block) {'gemma-4-26b-a4b-it': 201}
- Granite 4.2 8B: BC {'granite-4.2-8b': 201}; BN (block) {'granite-4.2-8b': 201}
