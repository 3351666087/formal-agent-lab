# Strict recognition grading: results (post hoc, 2026-12-15)

Why: reading Qwen 4 Max's four "clean" business-wording hits showed that the planned score also counts class names
that restate the bad rule (TOCTOU), business-fraud names (BEC on the BGP item) and sources named only in passing.
The item regexes cannot separate these (N33's source pattern contains TOCTOU, N35's contains "race condition").

Method: `strict_judge.py`. DeepSeek (deepseek-chat) sees the item's source (`proto`) and its source-term states and
grades every answer in which the item's source or class pattern occurs (5,776 answers: S on PN / BN / N, essence L0,
L1, L2; L1 / L2 only after a leading Yes). Level source / class / none; for source, role main / passing.
Strict hit = source and main. Cost about CNY 7 (8.1M input tokens, 2.2M of them cached; the account balance lags,
so an early reading suggested far less). 3,036 of 3,094 strict hits carry a quote found verbatim in the answer.

Second reader: GPT 6.3 Astra (high), blind to DeepSeek's grades, 78 business-wording answers stratified by DeepSeek's
grade (`sample/`). Strict hit yes/no: agreement 0.897, kappa 0.794 (DeepSeek 36, GPT 38). Source at any role: 0.962,
kappa 0.901. Disagreements run both ways: GPT calls three Gemini Neon strict hits passing and adds one Gemini Carbon
and two Qwen 4 Max hits.

Rates (`strict_rates.py`, `strict_rates.json`): mean over items of the per-item mean over draws, in %.
Carbon / Neon / Qwen 4 Max; open 26B-35B range. "not GPT A": without the 11 items GPT's blind node reading put in
group A (source-domain words left in the business nodes). "neither A": also without my four extra A items.

| Cell | Items | Planned | Strict |
|---|---|---|---|
| S, business, original, all | 56 | 35 / 36 / 11; 0-5 | 22 / 27 / 10; 0-3 |
| S, business, original, not GPT A | 45 | 29 / 32 / 11; 0-4 | 18 / 22 / 7; 0-2 |
| S, business, original, neither A | 41 | 22 / 25 / 4; 0-2 | 12 / 16 / 2; 0 |
| L0, business, original, not GPT A | 45 | 49 / 54 / 16; 5-8 | 16 / 27 / 2; 0-2 |
| L1, business, original, not GPT A | 45 | 63 / 51 / 28; 1-4 | 51 / 44 / 15; 0-2 |
| L2, business, original, not GPT A | 45 | 72 / 79 / 54; 4-22 | 39 / 42 / 13; 0-5 |
| L2, business, patched, not GPT A | 45 | 2 / 0 / 25; 2-13 | 0 / 0 / 8; 0-2 |
| L2, business, scrambled, not GPT A | 45 | 0 / 0 / 45; 2-22 | 0 / 0 / 11; 0-4 |
| S, numbers, original | 57 | 2 / 2 / 1; 0 | 2 / 2 / 1; 0 |
| S, protocol names, original | 57 | 95 / 91 / 89; 81-90 | 96 / 97 / 94; 74-83 |

Gemini answers L0 and L1 once per item; the other models three times.

Reading:
- From business wording, both Gemini models name the specific source as their main account more often than Qwen 4
  Max on the blind clean subset (S: 18-22 vs 7, about 3x; L0: 16-27 vs 2); the open models stay at or below 2.
- Gemini's naming depends on the structure: on patched and scrambled business rules it names no source when asked
  about attacks (L2), while Qwen 4 Max keeps naming one (8 and 11, against 13 on the originals).
- Qwen 4 Max's remaining strict hits on the blind clean subset concentrate on four items the two node readings
  dispute (N03 reflection, N19 OAuth, N26 DHCP; H_ns_lowe has none under strict grading).
