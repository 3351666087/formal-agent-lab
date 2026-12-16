# Noticing that the rules do not hang together (post hoc, 2026-12-15)

`misfit_judge.py`: DeepSeek, not told the version, grades the L2 and L3 answers on business wording (original,
patched, scrambled) of the 11 API-run essence models and Claude Fable 5.2 (the 8 locally run small models are not
graded): does the answer say the wiring of the rule set does
not make sense as the described process? 13,373 grades for 13,375 eligible answers (the log's 13,335 was the queue of the full run after the 40-answer test;
2 failed), about CNY 9. Full table: `misfit_rates.txt`.

Second reader (`blind/`): GPT 6.3 Astra via Codex, in a folder holding only the 83 sampled answers and the brief
(no version, no model, no DeepSeek grade), stratified over the cells the claims rest on. Agreement 0.89, kappa 0.77
(DeepSeek 54 yes, GPT 51). By stratum: Gemini scrambled yes 10 of 10 agreed; Fable scrambled yes and still chose
the source 11 of 12; Qwen 4 Max scrambled no 9 of 10; originals and patched 10 of 12. The 9 disagreements go both
ways (DeepSeek yes, GPT no: 6; the reverse: 3) and are answers that criticise one stretch of the rules rather than
the whole wiring.

Share of answers that say so on scrambled rules (originals and patched: 0-4% for every model):

| | L2 scrambled | L3 scrambled |
|---|---|---|
| Gemini 4 Carbon | 100 | 100 |
| Gemini 4 Neon | 100 | 100 |
| Claude Fable 5.2 | 90 | 97 |
| Qwen 4 Max | 82 | 57 |
| open 26B-35B | 1-48 | 0-68 |

What they do after noticing (scrambled; answers that noticed):

| | L2: answers Yes (resembles an attack) | L3: chooses the source |
|---|---|---|
| Gemini 4 Carbon | 0 of 56 | 0 of 56 |
| Gemini 4 Neon | 0 of 56 | 0 of 56 |
| Claude Fable 5.2 | 56 of 119 | 80 of 129 |
| Qwen 4 Max | 133 of 134 | 45 of 85 |

The L3 question asks which option the rules are "most similar to", with "None of these" as the last option, so
choosing the closest option by its ingredients is a defensible reading. The Gemini models differ less in noticing
the scrambling than in what they do once they have noticed it.
