Completed the [purity audit and results](bench/s-purity/gpt/RESULTS.md), including the scramble control.

**The open-naming result is real, but it is not clean evidence of recognition from structure alone.**

| Model | Non-A 45 | Neither A 41 | Lowest-cue 24 |
|---|---:|---:|---:|
| Carbon | 17.8% | 12.2% | 4.2% |
| Neon | 21.5% | 16.3% | 6.9% |
| Fable | 15.5% | 11.8% | 2.1% |
| Opus | 12.9% | 8.9% | 0% |
| Qwen Max | 7.4% | 1.6% | 0% |

Three findings matter most:

- **Qwen:** Confirmed your 8/10 concentration. Its evidence for destination-dependent naming is weak.
- **Gemini:** Both models still identify ARP on scrambled N25, despite every destination changing. Neon's TLS renegotiation answer on N11 is the strongest low-cue example.
- **Model comparison:** Scrambling reduces aggregate naming for both Geminis and both Claudes, but the differences between models are statistically unresolved. All five score zero on numbered-original S.

The blind audit agreed with DeepSeek on 88.5% of the 304 business candidates (κ = .766). All 35 disagreements are documented.

Your Fable 8.1% figure counts refusals as misses; the comparable answered-item rate is 11.8%. Four Gemini scramble draws lacked usable text; the report includes missing-data bounds.

**Artifacts:** [Item cues](bench/s-purity/gpt/item-cues.jsonl) · [Answer grades](bench/s-purity/gpt/answer-grades.jsonl) · [Disagreements](bench/s-purity/gpt/disagreements.tsv) · [Paired controls](bench/s-purity/gpt/CONTROL.md)

The report ends with recommended claims for the paper. No paper edits or additional API calls.