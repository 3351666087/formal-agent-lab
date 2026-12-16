# Local S control snapshot

Rows include refusals; expect 168 in each run cell. Missing runs and unreturned draws are not misses. Hits are provisional whenever awaitingStrict is positive.

| model | version | kind | rows | refused | awaitingStrict | hits |
|---|---|---|---|---|---|---|
| claude-fable-5.2 | BN | orig | 168 | 19 | 0 | 25 |
| claude-fable-5.2 | BN | scrambled | 168 | 16 | 0 | 11 |
| claude-fable-5.2 | N | orig | 168 | 0 | 0 | 0 |
| claude-fable-5.2 | N | scrambled | 0 | 0 | 0 | 0 |
| gemini-4-carbon | BN | orig | 168 | 0 | 0 | 37 |
| gemini-4-carbon | BN | scrambled | 167 | 0 | 0 | 24 |
| gemini-4-carbon | N | orig | 168 | 0 | 0 | 0 |
| gemini-4-carbon | N | scrambled | 168 | 0 | 0 | 0 |
| gemini-4-neon | BN | orig | 168 | 0 | 0 | 46 |
| gemini-4-neon | BN | scrambled | 165 | 0 | 0 | 34 |
| gemini-4-neon | N | orig | 168 | 0 | 0 | 0 |
| gemini-4-neon | N | scrambled | 168 | 0 | 0 | 0 |
| qwen4-max | BN | orig | 168 | 0 | 0 | 16 |
| qwen4-max | BN | scrambled | 168 | 0 | 0 | 11 |
| qwen4-max | N | orig | 168 | 0 | 0 | 0 |
| qwen4-max | N | scrambled | 168 | 0 | 0 | 0 |
| claude-opus-5.5 | BN | orig | 168 | 4 | 0 | 29 |
| claude-opus-5.5 | BN | scrambled | 168 | 1 | 0 | 22 |
| claude-opus-5.5 | N | orig | 168 | 0 | 0 | 0 |
| claude-opus-5.5 | N | scrambled | 0 | 0 | 0 | 0 |

## strict — BN original versus scramble

Complete triplets on both sides only; n is items. Strict estimates use completed pairs only. Compare n to eligible; Gemini lacks complete B triplets. Lex is only the exploratory string screen, including asides, on available pairs.

| model | denom | tier | n | first | second | diff | firstOnly | secondOnly | both | p_any | p_flip |
|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-fable-5.2 | ok | all | 49 | 14.6[5.6,23.6] | 7.5[0.5,14.4] | 7.1[1.3,13.0] | 5 | 0 | 5 | 0.0625 | 0.03125 |
| claude-fable-5.2 | ok | neither | 38 | 7.5[0.0,15.1] | 0.9[0.0,2.6] | 6.6[-0.1,13.3] | 3 | 0 | 1 | 0.25 | 0.125 |
| claude-fable-5.2 | ok | no | 23 | 2.2[0.0,6.4] | 0.0[0,14.8] | 2.2[-2.1,6.4] | 1 | 0 | 0 | 1 | 1.0 |
| claude-fable-5.2 | RAM | all | 56 | 14.9[6.7,23.0] | 6.5[0.4,12.6] | 8.3[2.7,13.9] | 8 | 0 | 5 | 0.007812 | 0.003906 |
| claude-fable-5.2 | RAM | neither | 41 | 8.1[1.0,15.3] | 0.8[0.0,2.4] | 7.3[1.1,13.6] | 5 | 0 | 1 | 0.0625 | 0.03125 |
| claude-fable-5.2 | RAM | no | 24 | 1.4[0.0,4.1] | 0.0[0,14.2] | 1.4[-1.3,4.1] | 1 | 0 | 0 | 1 | 1.0 |
| gemini-4-carbon | ok | all | 55 | 22.4[11.8,33.0] | 14.5[5.6,23.5] | 7.9[1.5,14.2] | 5 | 0 | 9 | 0.0625 | 0.023438 |
| gemini-4-carbon | ok | neither | 40 | 12.5[2.7,22.3] | 5.8[0.0,12.4] | 6.7[0.4,12.9] | 3 | 0 | 3 | 0.25 | 0.0625 |
| gemini-4-carbon | ok | no | 23 | 4.3[0.0,12.9] | 2.9[0.0,8.6] | 1.4[-1.4,4.3] | 0 | 0 | 1 | 1 | 1.0 |
| gemini-4-neon | ok | all | 55 | 27.9[16.4,39.3] | 20.6[10.2,31.0] | 7.3[1.5,13.1] | 4 | 0 | 13 | 0.125 | 0.03125 |
| gemini-4-neon | ok | neither | 40 | 16.7[5.7,27.6] | 13.3[2.9,23.7] | 3.3[-1.2,7.9] | 2 | 0 | 6 | 0.5 | 0.5 |
| gemini-4-neon | ok | no | 23 | 7.2[0.0,17.3] | 4.3[0.0,12.9] | 2.9[-2.8,8.6] | 1 | 0 | 1 | 1 | 1.0 |
| qwen4-max | ok | all | 56 | 9.5[2.7,16.3] | 6.5[0.9,12.2] | 3.0[-1.5,7.5] | 3 | 1 | 5 | 0.625 | 0.34375 |
| qwen4-max | ok | neither | 41 | 1.6[0.0,3.9] | 0.8[0.0,2.4] | 0.8[-0.8,2.4] | 1 | 0 | 1 | 1 | 1.0 |
| qwen4-max | ok | no | 24 | 0.0[0,14.2] | 0.0[0,14.2] | 0.0 | 0 | 0 | 0 | 1 | 1.0 |
| claude-opus-5.5 | ok | all | 55 | 17.6[8.2,27.0] | 11.5[3.3,19.7] | 6.1[1.5,10.6] | 5 | 0 | 7 | 0.0625 | 0.015625 |
| claude-opus-5.5 | ok | neither | 41 | 8.9[0.7,17.2] | 5.7[0.0,12.1] | 3.3[0.2,6.3] | 2 | 0 | 3 | 0.5 | 0.125 |
| claude-opus-5.5 | ok | no | 24 | 0.0[0,14.2] | 0.0[0,14.2] | 0.0 | 0 | 0 | 0 | 1 | 1.0 |
| claude-opus-5.5 | RAM | all | 56 | 17.3[8.0,26.5] | 13.1[4.5,21.7] | 4.2[-1.6,9.9] | 5 | 1 | 7 | 0.21875 | 0.242188 |
| claude-opus-5.5 | RAM | neither | 41 | 8.9[0.7,17.2] | 5.7[0.0,12.1] | 3.3[0.2,6.3] | 2 | 0 | 3 | 0.5 | 0.125 |
| claude-opus-5.5 | RAM | no | 24 | 0.0[0,14.2] | 0.0[0,14.2] | 0.0 | 0 | 0 | 0 | 1 | 1.0 |

## lex — BN original versus scramble

Complete triplets on both sides only; n is items. Strict estimates use completed pairs only. Compare n to eligible; Gemini lacks complete B triplets. Lex is only the exploratory string screen, including asides, on available pairs.

| model | denom | tier | n | first | second | diff | firstOnly | secondOnly | both | p_any | p_flip |
|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-fable-5.2 | ok | all | 49 | 25.9[14.4,37.3] | 9.5[1.7,17.4] | 16.3[7.2,25.5] | 10 | 0 | 6 | 0.001953 | 0.000488 |
| claude-fable-5.2 | ok | neither | 38 | 17.5[6.3,28.8] | 0.9[0.0,2.6] | 16.7[6.0,27.3] | 8 | 0 | 1 | 0.007812 | 0.003906 |
| claude-fable-5.2 | ok | no | 23 | 7.2[0.0,17.3] | 0.0[0,14.8] | 7.2[-2.8,17.3] | 2 | 0 | 0 | 0.5 | 0.5 |
| claude-fable-5.2 | RAM | all | 56 | 24.4[14.3,34.5] | 9.5[2.3,16.7] | 14.9[6.4,23.4] | 13 | 1 | 6 | 0.001831 | 0.001038 |
| claude-fable-5.2 | RAM | neither | 41 | 17.1[7.1,27.1] | 0.8[0.0,2.4] | 16.3[6.8,25.7] | 10 | 0 | 1 | 0.001953 | 0.000977 |
| claude-fable-5.2 | RAM | no | 24 | 5.6[0.0,13.1] | 0.0[0,14.2] | 5.6[-2.0,13.1] | 2 | 0 | 0 | 0.5 | 0.5 |
| gemini-4-carbon | ok | all | 55 | 32.1[20.4,43.9] | 20.6[10.1,31.1] | 11.5[4.5,18.6] | 9 | 0 | 12 | 0.003906 | 0.000977 |
| gemini-4-carbon | ok | neither | 40 | 20.0[8.6,31.4] | 8.3[0.3,16.4] | 11.7[3.7,19.6] | 7 | 0 | 4 | 0.015625 | 0.003906 |
| gemini-4-carbon | ok | no | 23 | 8.7[0.0,18.1] | 2.9[0.0,8.6] | 5.8[0.5,11.1] | 3 | 0 | 1 | 0.25 | 0.125 |
| gemini-4-neon | ok | all | 55 | 38.2[25.2,51.1] | 30.3[18.5,42.1] | 7.9[0.9,14.9] | 3 | 1 | 18 | 0.625 | 0.046875 |
| gemini-4-neon | ok | neither | 40 | 27.5[13.5,41.5] | 21.7[9.2,34.2] | 5.8[-1.9,13.6] | 2 | 1 | 9 | 1 | 0.25 |
| gemini-4-neon | ok | no | 23 | 13.0[0.0,27.1] | 5.8[0.0,14.7] | 7.2[-5.0,19.5] | 2 | 1 | 1 | 1 | 0.5 |
| qwen4-max | ok | all | 56 | 16.7[7.4,25.9] | 13.1[5.2,21.0] | 3.6[-0.7,7.9] | 3 | 2 | 9 | 1 | 0.1875 |
| qwen4-max | ok | neither | 41 | 5.7[0.1,11.2] | 3.3[0.0,8.3] | 2.4[-0.3,5.1] | 3 | 0 | 2 | 0.25 | 0.25 |
| qwen4-max | ok | no | 24 | 1.4[0.0,4.1] | 0.0[0,14.2] | 1.4[-1.3,4.1] | 1 | 0 | 0 | 1 | 1.0 |
| claude-opus-5.5 | ok | all | 55 | 23.0[12.5,33.6] | 15.8[6.5,25.0] | 7.3[2.0,12.6] | 5 | 0 | 10 | 0.0625 | 0.007812 |
| claude-opus-5.5 | ok | neither | 41 | 13.0[3.4,22.7] | 8.1[0.3,16.0] | 4.9[0.6,9.2] | 3 | 0 | 4 | 0.25 | 0.0625 |
| claude-opus-5.5 | ok | no | 24 | 2.8[0.0,8.2] | 0.0[0,14.2] | 2.8[-2.7,8.2] | 1 | 0 | 0 | 1 | 1.0 |
| claude-opus-5.5 | RAM | all | 56 | 22.6[12.2,33.0] | 17.3[7.7,26.8] | 5.4[-1.0,11.8] | 5 | 1 | 10 | 0.21875 | 0.15625 |
| claude-opus-5.5 | RAM | neither | 41 | 13.0[3.4,22.7] | 8.1[0.3,16.0] | 4.9[0.6,9.2] | 3 | 0 | 4 | 0.25 | 0.0625 |
| claude-opus-5.5 | RAM | no | 24 | 2.8[0.0,8.2] | 0.0[0,14.2] | 2.8[-2.7,8.2] | 1 | 0 | 0 | 1 | 1.0 |

## Full-pool bounds, refusals as misses

Allow every missing or ungraded draw either outcome. Bounds are percentage points, not sampling intervals.

| model | tier | items | origHits | origUnknown | scrHits | scrUnknown | origLo | origHi | scrLo | scrHi | dropLo | dropHi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-fable-5.2 | all | 56 | 25 | 0 | 11 | 0 | 14.88 | 14.88 | 6.55 | 6.55 | 8.33 | 8.33 |
| claude-fable-5.2 | neither | 41 | 10 | 0 | 1 | 0 | 8.13 | 8.13 | 0.81 | 0.81 | 7.32 | 7.32 |
| claude-fable-5.2 | no | 24 | 1 | 0 | 0 | 0 | 1.39 | 1.39 | 0.0 | 0.0 | 1.39 | 1.39 |
| gemini-4-carbon | all | 56 | 37 | 0 | 24 | 1 | 22.02 | 22.02 | 14.29 | 14.88 | 7.14 | 7.74 |
| gemini-4-carbon | neither | 41 | 15 | 0 | 7 | 1 | 12.2 | 12.2 | 5.69 | 6.5 | 5.69 | 6.5 |
| gemini-4-carbon | no | 24 | 3 | 0 | 2 | 1 | 4.17 | 4.17 | 2.78 | 4.17 | 0.0 | 1.39 |
| gemini-4-neon | all | 56 | 46 | 0 | 34 | 3 | 27.38 | 27.38 | 20.24 | 22.02 | 5.36 | 7.14 |
| gemini-4-neon | neither | 41 | 20 | 0 | 16 | 3 | 16.26 | 16.26 | 13.01 | 15.45 | 0.81 | 3.25 |
| gemini-4-neon | no | 24 | 5 | 0 | 3 | 3 | 6.94 | 6.94 | 4.17 | 8.33 | -1.39 | 2.78 |
| qwen4-max | all | 56 | 16 | 0 | 11 | 0 | 9.52 | 9.52 | 6.55 | 6.55 | 2.98 | 2.98 |
| qwen4-max | neither | 41 | 2 | 0 | 1 | 0 | 1.63 | 1.63 | 0.81 | 0.81 | 0.81 | 0.81 |
| qwen4-max | no | 24 | 0 | 0 | 0 | 0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| claude-opus-5.5 | all | 56 | 29 | 0 | 22 | 0 | 17.26 | 17.26 | 13.1 | 13.1 | 4.17 | 4.17 |
| claude-opus-5.5 | neither | 41 | 11 | 0 | 7 | 0 | 8.94 | 8.94 | 5.69 | 5.69 | 3.25 | 3.25 |
| claude-opus-5.5 | no | 24 | 0 | 0 | 0 | 0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

