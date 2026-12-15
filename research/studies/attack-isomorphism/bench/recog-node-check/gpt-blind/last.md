Completed `tags.jsonl` and verified all 56 lines parse as JSON, match the item IDs in order, and contain verbatim evidence where required.

| Group | Count |
|---|---:|
| A — Source domain carried over | 11 |
| B — Security-control vocabulary only | 29 |
| C — Clean | 16 |

**Known schemes:** 4.

The hardest calls were `N06_kerberos_replay` and `N27_icmp_redirect`, where everyday vocabulary retains source-domain terms, and `N14_knob` and `N38_erc20_approve`, where the business wording preserves a distinctive mechanism or quantity. I classified all four as A and explained the decisions in their notes.