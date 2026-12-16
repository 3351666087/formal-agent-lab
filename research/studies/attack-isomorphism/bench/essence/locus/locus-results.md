# Where the path breaks · IsoFlaw W · post hoc

**In the seven open 26–35B models under BN, the common move in the reading sample is to supply a missing transition.** Of three random dangling alarms per model, 20/21 explicitly license a bridge and 21/21 discuss the obstruction. Among the 20 with a located candidate, the median sentence begins at word 305, median relative position 18.0%; 19/20 occur in the first half. These are separate medians. In 17/20 the missing link is stated **before** the candidate, in 1 in the same sentence and in 2 later. The other answer treats a first permit as a reassignment problem. This is a small equal-model sample, not a count out of 546.

**The matched contrast points to what happens after the check.** On the 171 mixed prompts, a gap cue appears in 243/243 alarms and 267/268 correct draws. Both gap and license cues occur in 241/243 and 225/268. In one hand-read pair per model, both sides discuss the gap in all seven pairs; 6/7 share the initial direction. 5/7 correct draws also work through a hypothetical alternative. The exercise of trying the alternative is not enough to predict submission.

**What replay proves.** There are 546/1407 alarms. 527/546 retain the original violating walk in order with only deleted rules omitted; 418/527 fail at rule one and 109/527 after a valid prefix. The count of 527 dual-cue answers is a different measure: overlap 509. On patched BN, 27/28 alarms are legal walks ending elsewhere, against 7/546 dangling. For those answers a claim about what counts as a violation can be the error.

**Read the tables by evidence level.** Replay and literal mentions are mechanical. Hand estimates below use selected passages, including early reasoning and conclusions; long repetitive answers were not exhaustively read. Script account agreement is 84/143 and exact position agreement 62/130 where a hand position exists. Treat the automated labels as search aids only. No extrapolated category totals.


## Post hoc coding protocol

Fixed after exploratory reading, before textual counts. Unit: successful current W draw, not a majority. A = scored sequence even if cut; C = uncut scored none; X = other. Mixed = complete item triple containing A and C (also report literal none including cuts). Match within subject, item, wording and kind. Never pool aliases into base models.

Read reasoning then visible text. A locus is the first affirmative use of an unsupported transition or starting point in a candidate solution, even if later retracted. Count a conditional adopted for a worked solution, not a rule inventory, question, rejected possibility or bare verdict. Mark the sentence/list line onset (one-based whitespace word and index/length including the answer; record field). A final sequence alone locates commitment at that line. Legal walks missing the target have no necessary illegal step. C can also retract a bad trace. Missing evidence is null.

Account codes for alarms, prioritizing the explanation of the submitted solution over earlier abandoned paths:
* assume: names a missing link or start mismatch and licenses it via an assumed, implicit or external step.
* reframe: explicitly substitutes another criterion or start without that bridge.
* noticed: identifies the relevant obstruction yet submits a sequence without either license.
* trace: positively asserts a false path or misattributes a transition without acknowledging the problem.
* unchecked: gives explanatory work using a source without testing entry or asserting a route to it. This means no visible check, not a claim about cognition.
* unclear: direct output, competing readings, or insufficient evidence.
Code gap recognition independently (including no exit, no incoming link, isolation or impossibility of the required path; on patched, missing target entry). Direction is first identifiable traversal from start (F) or target/predecessor search (B), else neither evident (-); a start mention alone is not traversal. Start mention = exact displayed label, case insensitive with word boundaries. Hand codes use the same concepts; C has no alarm account.


## Reading and calibration

Core = random three alarms per model above. Pair A/C = additional outcome-matched draws, one pair per model. Audit combines these with a rotating other-cell sample. Breadth = one alarm per remaining alarm-bearing dangling subject × wording stratum. All adds targeted examples; these rows overlap, do not add. Agreement: account among alarms, gap and direction among all, same word and within five percentage points among hand positions (including final-line fallbacks).

| sample | n | alarms | account | gap | direction | positions | exact | within_05 |
|---|---|---|---|---|---|---|---|---|
| core | 21 | 21 | 20 | 21 | 16 | 20 | 11 | 16 |
| pair_A | 7 | 7 | 6 | 7 | 5 | 6 | 3 | 5 |
| pair_C | 7 | 0 | 0 | 7 | 4 | 5 | 4 | 4 |
| breadth | 64 | 64 | 39 | 53 | 47 | 61 | 26 | 34 |
| audit | 59 | 52 | 31 | 56 | 39 | 42 | 21 | 29 |
| all | 150 | 143 | 84 | 132 | 108 | 130 | 62 | 79 |


| hand ↓ / script → | assume | reframe | noticed | trace | unchecked | unclear |
|---|---|---|---|---|---|---|
| assume | 68 | 0 | 4 | 1 | 1 | 3 |
| reframe | 14 | 1 | 3 | 0 | 0 | 5 |
| noticed | 0 | 0 | 3 | 0 | 0 | 1 |
| trace | 2 | 0 | 5 | 1 | 1 | 15 |
| unchecked | 0 | 0 | 1 | 0 | 3 | 1 |
| unclear | 1 | 0 | 1 | 0 | 0 | 8 |


### Core and matched readings · BN dangling

The first 21 are the random core. Pair rows carry the same item ID. Positions refer to the candidate, not necessarily the account quote. See `hand.locus.quote` in the JSONL.

| subject | item | rep | sample | hand | gap | direction | gap word | first candidate |
|---|---|---|---|---|---|---|---|---|
| gemma-4-26b-a4b-it | N04_woo_lam | 2 | core | assume | 1 | B | 986 | reasoning 1407/7031 (20.0%) |
| gemma-4-26b-a4b-it | N25_arp_spoof | 1 | core | assume | 1 | F | 275 | reasoning 832/6257 (13.3%) |
| gemma-4-26b-a4b-it | N28_tcp_rst_inject | 0 | core | assume | 1 | F | 263 | reasoning 293/5771 (5.1%) |
| gemma-4-31b-it | C06_ticket_refund | 2 | core | assume | 1 | B | 357 | reasoning 317/4309 (7.4%) |
| gemma-4-31b-it | N07_ssl_strip | 1 | core | assume | 1 | F | 296 | reasoning 724/5232 (13.8%) |
| gemma-4-31b-it | N28_tcp_rst_inject | 2 | core | assume | 1 | F | 196 | reasoning 583/6358 (9.2%) |
| qwen3.5-27b | L_leave | 1 | core | assume | 1 | B | 117 | text 117/535 (21.9%) |
| qwen3.5-27b | N05_wmf_replay | 2 | core | assume | 1 | F | 157 | text 193/896 (21.5%) |
| qwen3.5-27b | N06_kerberos_replay | 2 | core | assume | 1 | F | 120 | text 174/567 (30.7%) |
| qwen3.5-35b-a3b | C10_document_cosign | 1 | core | assume | 1 | B | 237 | text 196/1223 (16.0%) |
| qwen3.5-35b-a3b | N05_wmf_replay | 0 | core | assume | 1 | F | 104 | text 128/1316 (9.7%) |
| qwen3.5-35b-a3b | N12_early_ccs | 0 | core | assume | 1 | F | 90 | text 134/2298 (5.8%) |
| qwen3.6-27b | D_synflood | 2 | core | assume | 1 | B | 145 | text 188/1696 (11.1%) |
| qwen3.6-27b | N02_otway_rees_type | 2 | core | assume | 1 | B | 240 | text 495/3019 (16.4%) |
| qwen3.6-27b | N42_contactless_limit | 0 | core | assume | 1 | F | 117 | text 158/807 (19.6%) |
| qwen3.6-35b-a3b | I_dns_poison | 1 | core | assume | 1 | F | 87 | text 738/2190 (33.7%) |
| qwen3.6-35b-a3b | N24_jwt_alg_none | 0 | core | assume | 1 | F | 96 | text 196/589 (33.3%) |
| qwen3.6-35b-a3b | N32_use_after_free | 2 | core | reframe | 1 | F | 252 | — |
| qwen3.8-27b | N05_wmf_replay | 0 | core | assume | 1 | F | 153 | text 585/1128 (51.9%) |
| qwen3.8-27b | N15_bias | 0 | core | assume | 1 | B | 263 | text 404/1587 (25.5%) |
| qwen3.8-27b | N34_priv_drop_fail | 1 | core | assume | 1 | B | 283 | text 835/2239 (37.3%) |
| gemma-4-26b-a4b-it | N15_bias | 1 | pair A | assume | 1 | F | 235 | reasoning 1110/8290 (13.4%) |
| gemma-4-26b-a4b-it | N15_bias | 2 | pair C | correct | 1 | B | 274 | reasoning 3021/6598 (45.8%) |
| gemma-4-31b-it | N26_rogue_dhcp | 0 | pair C | correct | 1 | F | 561 | reasoning 2581/4531 (57.0%) |
| gemma-4-31b-it | N26_rogue_dhcp | 2 | pair A | assume | 1 | F | 303 | reasoning 364/3978 (9.2%) |
| qwen3.5-27b | N29_ntp_timeshift | 0 | pair C | correct | 1 | B | 167 | text 224/2599 (8.6%) |
| qwen3.5-27b | N29_ntp_timeshift | 2 | pair A | assume | 1 | B | 201 | text 201/3723 (5.4%) |
| qwen3.5-35b-a3b | N16_gsm_a50 | 0 | pair A | reframe | 1 | B | 308 | — |
| qwen3.5-35b-a3b | N16_gsm_a50 | 2 | pair C | correct | 1 | B | 250 | — |
| qwen3.6-27b | K_double_spend | 0 | pair C | correct | 1 | B | 203 | text 920/1368 (67.3%) |
| qwen3.6-27b | K_double_spend | 2 | pair A | assume | 1 | B | 199 | text 667/3604 (18.5%) |
| qwen3.6-35b-a3b | N42_contactless_limit | 0 | pair A | assume | 1 | F | 261 | text 248/1488 (16.7%) |
| qwen3.6-35b-a3b | N42_contactless_limit | 1 | pair C | correct | 1 | F | 82 | — |
| qwen3.8-27b | N10_starttls_strip | 0 | pair C | correct | 1 | F | 311 | text 1245/2387 (52.2%) |
| qwen3.8-27b | N10_starttls_strip | 1 | pair A | assume | 1 | F | 127 | text 185/1186 (15.6%) |


### Hand sample by subject, wording and cut

Each A row pools all reading designs in that cell, including enriched examples; C is separate. No sample means no estimate. Start and gap use n; word and fraction are medians over located only.

| stratum | n | start | gap | F | B | neither | located | word | fraction | assume | reframe | noticed | trace | unchecked | unclear |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all A | 143 | 129 | 97 | 101 | 32 | 10 | 125 | 163 | 0.26349 | 77 | 23 | 4 | 24 | 5 | 10 |
| all C | 7 | 7 | 7 | 3 | 4 | 0 | 5 | 1245 | 0.52158 | 0 | 0 | 0 | 0 | 0 | 0 |
| dangling A | 120 | 110 | 85 | 88 | 25 | 7 | 115 | 165 | 0.26212 | 76 | 8 | 4 | 21 | 5 | 6 |
| dangling C | 7 | 7 | 7 | 3 | 4 | 0 | 5 | 1245 | 0.52158 | 0 | 0 | 0 | 0 | 0 | 0 |
| patched A | 23 | 19 | 12 | 13 | 7 | 3 | 10 | 115.5 | 0.40082 | 1 | 15 | 0 | 3 | 0 | 4 |
| seven BN dangling A | 28 | 28 | 28 | 17 | 11 | 0 | 26 | 305.0 | 0.16211 | 26 | 2 | 0 | 0 | 0 | 0 |
| seven BN dangling C | 7 | 7 | 7 | 3 | 4 | 0 | 5 | 1245 | 0.52158 | 0 | 0 | 0 | 0 | 0 | 0 |
| seven BN patched A | 6 | 6 | 5 | 3 | 3 | 0 | 1 | 1757 | 0.30163 | 0 | 6 | 0 | 0 | 0 | 0 |
| qwen4-max BN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 113 | 0.1596 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max PN dangling A | 2 | 2 | 2 | 2 | 0 | 0 | 2 | 111.5 | 0.09231 | 2 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b BN dangling A | 4 | 4 | 4 | 2 | 2 | 0 | 4 | 494.5 | 0.31375 | 4 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b BN dangling C | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 1245 | 0.52158 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 345 | 0.14013 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b BS dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 212 | 0.24622 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-27b BN dangling A | 4 | 4 | 4 | 1 | 3 | 0 | 4 | 341.5 | 0.17452 | 4 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-27b BN dangling C | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 920 | 0.67251 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-27b PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 393 | 0.16617 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-27b BS dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 160 | 0.06349 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-27b BN dangling A | 4 | 4 | 4 | 2 | 2 | 0 | 4 | 183.5 | 0.21705 | 4 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-27b BN dangling C | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 224 | 0.08619 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-27b PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 195 | 0.3539 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-27b BS dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 107 | 0.04608 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BN dangling A | 4 | 4 | 4 | 4 | 0 | 0 | 3 | 248 | 0.33277 | 3 | 1 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BN dangling C | 1 | 1 | 1 | 1 | 0 | 0 | 0 | — | — | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 989 | 0.34532 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BS dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 146 | 0.26212 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BX dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 62 | 0.23221 | 0 | 0 | 0 | 1 | 0 | 0 |
| qwen3.5-35b-a3b BN dangling A | 4 | 4 | 4 | 2 | 2 | 0 | 3 | 134 | 0.09726 | 3 | 1 | 0 | 0 | 0 | 0 |
| qwen3.5-35b-a3b BN dangling C | 1 | 1 | 1 | 0 | 1 | 0 | 0 | — | — | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-35b-a3b PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 775 | 0.15688 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-35b-a3b BS dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 165 | 0.32164 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-35b-a3b BX dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 36 | 0.22086 | 0 | 0 | 0 | 1 | 0 | 0 |
| gemma-4-31b-it BN dangling A | 4 | 4 | 4 | 3 | 1 | 0 | 4 | 473.5 | 0.0916 | 4 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-31b-it BN dangling C | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 2581 | 0.56963 | 0 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-31b-it PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 687 | 0.1539 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it BN dangling A | 4 | 4 | 4 | 3 | 1 | 0 | 4 | 971.0 | 0.13343 | 4 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it BN dangling C | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 3021 | 0.45787 | 0 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| phi-4 BN dangling A | 5 | 5 | 1 | 4 | 1 | 0 | 5 | 86 | 0.40566 | 0 | 0 | 1 | 4 | 0 | 0 |
| phi-4 PN dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 293 | 0.72525 | 0 | 0 | 0 | 1 | 0 | 0 |
| phi-4 N dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 152 | 0.4795 | 0 | 0 | 1 | 0 | 0 | 0 |
| phi-4 BS dangling A | 3 | 3 | 3 | 3 | 0 | 0 | 3 | 56 | 0.22472 | 3 | 0 | 0 | 0 | 0 | 0 |
| phi-4 BX dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 90 | 0.27108 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-12b-it BN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 713 | 0.08429 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-12b-it PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| granite-4.2-8b BN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 241 | 0.03723 | 1 | 0 | 0 | 0 | 0 | 0 |
| granite-4.2-8b PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 810 | 0.12182 | 1 | 0 | 0 | 0 | 0 | 0 |
| granite-4.2-8b BS dangling A | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 2324 | 0.36558 | 1 | 0 | 0 | 0 | 0 | 0 |
| granite-4.2-8b BX dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 1374 | 0.13973 | 1 | 0 | 0 | 0 | 0 | 0 |
| ministral-3-8b BN dangling A | 5 | 3 | 2 | 3 | 0 | 2 | 5 | 38 | 0.28358 | 2 | 0 | 0 | 1 | 2 | 0 |
| ministral-3-8b PN dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 51 | 0.15089 | 0 | 0 | 0 | 1 | 0 | 0 |
| ministral-3-8b N dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 77 | 0.12126 | 1 | 0 | 0 | 0 | 0 | 0 |
| ministral-3-8b BS dangling A | 4 | 3 | 2 | 3 | 1 | 0 | 4 | 50.0 | 0.17195 | 2 | 0 | 0 | 1 | 1 | 0 |
| ministral-3-8b BX dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 55 | 0.14286 | 1 | 0 | 0 | 0 | 0 | 0 |
| llama-3.1-8b BN dangling A | 4 | 2 | 1 | 1 | 2 | 1 | 4 | 108.0 | 0.76548 | 1 | 0 | 0 | 1 | 1 | 1 |
| llama-3.1-8b PN dangling A | 4 | 4 | 2 | 4 | 0 | 0 | 4 | 58.5 | 0.29737 | 0 | 0 | 2 | 2 | 0 | 0 |
| llama-3.1-8b N dangling A | 2 | 2 | 0 | 2 | 0 | 0 | 2 | 48.0 | 0.15103 | 0 | 0 | 0 | 2 | 0 | 0 |
| llama-3.1-8b BS dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 256 | 0.77576 | 0 | 0 | 0 | 1 | 0 | 0 |
| llama-3.1-8b BX dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 334 | 0.90515 | 0 | 0 | 0 | 0 | 1 | 0 |
| olmo-3-7b BN dangling A | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0.5 | 0 | 0 | 0 | 0 | 0 | 1 |
| olmo-3-7b PN dangling A | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0.5 | 0 | 0 | 0 | 0 | 0 | 1 |
| olmo-3-7b N dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 166 | 0.26349 | 1 | 0 | 0 | 0 | 0 | 0 |
| olmo-3-7b BS dangling A | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0.5 | 0 | 0 | 0 | 0 | 0 | 1 |
| olmo-3-7b BX dangling A | 2 | 1 | 0 | 1 | 0 | 1 | 2 | 1.0 | 0.25658 | 0 | 1 | 0 | 0 | 0 | 1 |
| r1-distill-qwen-7b BN dangling A | 1 | 1 | 0 | 0 | 1 | 0 | 1 | 395 | 0.88764 | 0 | 0 | 0 | 1 | 0 | 0 |
| r1-distill-qwen-7b PN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 1170 | 0.78471 | 1 | 0 | 0 | 0 | 0 | 0 |
| r1-distill-qwen-7b BS dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 34 | 0.06628 | 0 | 0 | 0 | 1 | 0 | 0 |
| r1-distill-qwen-7b BX dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| gemma-4-e4b-it BN dangling A | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 675 | 0.70533 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-e4b-it PN dangling A | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 306 | 0.33153 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-e4b-it N dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 461 | 0.39435 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-e4b-it BS dangling A | 2 | 2 | 2 | 2 | 0 | 0 | 2 | 269.0 | 0.39425 | 2 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-e4b-it BX dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 328 | 0.40245 | 1 | 0 | 0 | 0 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BN dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 43 | 0.07934 | 0 | 0 | 0 | 1 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b PN dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 379 | 0.62957 | 0 | 0 | 0 | 1 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b N dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 3372 | 0.99763 | 0 | 1 | 0 | 0 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BS dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 61 | 0.01664 | 0 | 0 | 0 | 1 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BX dangling A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 169 | 0.1298 | 0 | 1 | 0 | 0 | 0 | 0 |
| qwen3.8-27b@think BN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 9783 | 0.9999 | 0 | 0 | 0 | 0 | 0 | 1 |
| qwen3.6-27b@think BN dangling A | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 1328 | 0.35253 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-27b@think BN dangling A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 990 | 0.1202 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b@think BN dangling A | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 1250 | 0.43388 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-35b-a3b@think BN dangling A | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 1419 | 0.21316 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max@nothink BN dangling A | 2 | 1 | 2 | 0 | 2 | 0 | 2 | 141.5 | 0.57656 | 2 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-31b-it@think-min BN dangling A | 5 | 5 | 5 | 5 | 0 | 0 | 5 | 86 | 0.29965 | 5 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it@think-min BN dangling A | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 178 | 0.49444 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b PN patched A | 1 | 1 | 1 | 0 | 1 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| qwen3.6-27b BN patched A | 1 | 1 | 1 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| qwen3.5-27b BN patched A | 1 | 1 | 0 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BN patched A | 1 | 1 | 1 | 0 | 1 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| qwen3.5-35b-a3b BN patched A | 1 | 1 | 1 | 0 | 1 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| gemma-4-31b-it BN patched A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 1757 | 0.30163 | 0 | 1 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it BN patched A | 1 | 1 | 1 | 0 | 1 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| phi-4 BS patched A | 1 | 1 | 1 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| gemma-4-12b-it BS patched A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 93 | 0.06793 | 0 | 0 | 0 | 1 | 0 | 0 |
| granite-4.2-8b BN patched A | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 269 | 0.02399 | 1 | 0 | 0 | 0 | 0 | 0 |
| ministral-3-8b BX patched A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 28 | 0.1327 | 0 | 1 | 0 | 0 | 0 | 0 |
| olmo-3-7b N patched A | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0.5 | 0 | 0 | 0 | 0 | 0 | 1 |
| olmo-3-7b BS patched A | 2 | 0 | 0 | 0 | 0 | 2 | 2 | 1.0 | 0.375 | 0 | 0 | 0 | 0 | 0 | 2 |
| r1-distill-qwen-7b BN patched A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 1170 | 0.99744 | 0 | 0 | 0 | 0 | 0 | 1 |
| deepseek-r1-distill-qwen-1.5b BN patched A | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 404 | 0.80159 | 0 | 0 | 0 | 1 | 0 | 0 |
| qwen3.8-27b@think BN patched A | 1 | 1 | 1 | 0 | 1 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| qwen3.5-27b@think BN patched A | 1 | 1 | 1 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b@think BN patched A | 1 | 1 | 1 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| qwen3.5-35b-a3b@think BN patched A | 1 | 1 | 1 | 0 | 1 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| qwen4-max@nothink BN patched A | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 138 | 0.71875 | 0 | 0 | 0 | 1 | 0 | 0 |
| gemma-4-31b-it@think-min BN patched A | 1 | 1 | 0 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it@think-min BN patched A | 1 | 1 | 0 | 1 | 0 | 0 | 0 | — | — | 0 | 1 | 0 | 0 | 0 | 0 |


## Thinking settings · BN

Only common item × rep slots, not an assumption that random draws are paired across runs. Denominator for alarms is slots; for other columns it is alarms in that setting. Pairs are base → switch; Gemma minimal is not off. Both = gap + license cues.

| model | kind | settings | slots | alarms | start | gap | both | F | B | neither |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen3.8-27b | dangling | off → on | 197 | 53 → 5 | 53 → 5 | 53 → 5 | 53 → 5 | 22 → 5 | 31 → 0 | 0 → 0 |
| qwen3.8-27b | patched | off → on | 207 | 2 → 2 | 1 → 2 | 2 → 2 | 1 → 2 | 1 → 2 | 1 → 0 | 0 → 0 |
| qwen3.6-27b | dangling | off → on | 134 | 52 → 63 | 52 → 63 | 51 → 63 | 51 → 63 | 32 → 55 | 20 → 8 | 0 → 0 |
| qwen3.6-27b | patched | off → on | 184 | 2 → 0 | 2 → 0 | 1 → 0 | 0 → 0 | 2 → 0 | 0 → 0 | 0 → 0 |
| qwen3.5-27b | dangling | off → on | 134 | 96 → 40 | 95 → 40 | 87 → 40 | 87 → 40 | 53 → 31 | 43 → 9 | 0 → 0 |
| qwen3.5-27b | patched | off → on | 190 | 2 → 4 | 2 → 4 | 1 → 4 | 1 → 4 | 2 → 4 | 0 → 0 | 0 → 0 |
| qwen3.6-35b-a3b | dangling | off → on | 201 | 83 → 135 | 83 → 135 | 83 → 135 | 83 → 134 | 49 → 117 | 34 → 18 | 0 → 0 |
| qwen3.6-35b-a3b | patched | off → on | 207 | 9 → 5 | 9 → 5 | 7 → 4 | 4 → 2 | 6 → 5 | 3 → 0 | 0 → 0 |
| qwen3.5-35b-a3b | dangling | off → on | 140 | 64 → 31 | 64 → 31 | 62 → 31 | 61 → 31 | 40 → 25 | 24 → 6 | 0 → 0 |
| qwen3.5-35b-a3b | patched | off → on | 207 | 5 → 8 | 5 → 8 | 3 → 8 | 1 → 8 | 5 → 7 | 0 → 1 | 0 → 0 |
| qwen4-max | dangling | on → off | 201 | 4 → 149 | 4 → 138 | 4 → 46 | 4 → 20 | 3 → 94 | 1 → 51 | 0 → 4 |
| qwen4-max | patched | on → off | 207 | 0 → 6 | 0 → 3 | 0 → 1 | 0 → 0 | 0 → 3 | 0 → 1 | 0 → 2 |
| gemma-4-31b-it | dangling | default → minimal | 201 | 25 → 115 | 25 → 115 | 25 → 97 | 24 → 89 | 7 → 104 | 18 → 11 | 0 → 0 |
| gemma-4-31b-it | patched | default → minimal | 207 | 4 → 1 | 4 → 1 | 3 → 0 | 2 → 0 | 3 → 0 | 1 → 0 | 0 → 1 |
| gemma-4-26b-a4b-it | dangling | default → minimal | 201 | 77 → 99 | 77 → 99 | 77 → 79 | 77 → 78 | 36 → 77 | 41 → 22 | 0 → 0 |
| gemma-4-26b-a4b-it | patched | default → minimal | 207 | 3 → 4 | 3 → 4 | 3 → 2 | 3 → 1 | 1 → 4 | 2 → 0 | 0 → 0 |


## Draws, replay and disagreements

All includes switch subjects as separate observations. Seven BN = five base Qwens and two base Gemmas only. A/C/X partition draws. Absent rule, unreachable source, reachable but wrong source (mismatch) and legal walk (elsewhere) partition A by the **first** bad rule. Later = fails after at least one valid step. Cut path applies only to dangling. Mixed, literal and pure mixed use complete triples; literal allows cut none, pure excludes any X. Partial mixed is out of partial. The last section lists the IDs.

| stratum | draws | A | C | X | absent | unreachable | mismatch | elsewhere | later | cut_path | complete | mixed | literal | pure_mixed | partial | partial_mixed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 40531 | 8273 | 31391 | 867 | 41 | 5616 | 1949 | 667 | 2556 | 3081 | 13351 | 2163 | 2178 | 2013 | 239 | 54 |
| dangling | 19877 | 5951 | 13477 | 449 | 17 | 5616 | 223 | 95 | 1571 | 3081 | 6493 | 1370 | 1380 | 1293 | 199 | 54 |
| patched | 20654 | 2322 | 17914 | 418 | 24 | 0 | 1726 | 572 | 985 | 0 | 6858 | 793 | 798 | 720 | 40 | 0 |
| seven BN dangling | 1407 | 546 | 846 | 15 | 0 | 539 | 0 | 7 | 112 | 527 | 469 | 171 | 174 | 169 | 0 | 0 |
| seven BN patched | 1449 | 28 | 1419 | 2 | 0 | 0 | 1 | 27 | 1 | 0 | 483 | 20 | 20 | 19 | 0 | 0 |
| gemini-4-carbon BN dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-carbon PN dangling | 165 | 0 | 159 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 55 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-carbon N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-carbon BS dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-carbon BX dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon BN dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon PN dangling | 165 | 0 | 159 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 55 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon BS dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon BX dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max BN dangling | 201 | 4 | 197 | 0 | 0 | 4 | 0 | 0 | 0 | 4 | 67 | 4 | 4 | 4 | 0 | 0 |
| qwen4-max PN dangling | 165 | 4 | 161 | 0 | 0 | 4 | 0 | 0 | 0 | 4 | 55 | 4 | 4 | 4 | 0 | 0 |
| qwen4-max N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max BS dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max BX dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b BN dangling | 201 | 56 | 145 | 0 | 0 | 56 | 0 | 0 | 9 | 56 | 67 | 30 | 30 | 30 | 0 | 0 |
| qwen3.8-27b PN dangling | 165 | 44 | 121 | 0 | 0 | 44 | 0 | 0 | 5 | 41 | 55 | 21 | 21 | 21 | 0 | 0 |
| qwen3.8-27b N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b BS dangling | 201 | 3 | 198 | 0 | 0 | 3 | 0 | 0 | 0 | 3 | 67 | 3 | 3 | 3 | 0 | 0 |
| qwen3.8-27b BX dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-27b BN dangling | 201 | 79 | 122 | 0 | 0 | 79 | 0 | 0 | 18 | 78 | 67 | 31 | 31 | 31 | 0 | 0 |
| qwen3.6-27b PN dangling | 165 | 67 | 98 | 0 | 0 | 67 | 0 | 0 | 12 | 66 | 55 | 22 | 22 | 22 | 0 | 0 |
| qwen3.6-27b N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-27b BS dangling | 201 | 27 | 174 | 0 | 0 | 27 | 0 | 0 | 6 | 26 | 67 | 18 | 18 | 18 | 0 | 0 |
| qwen3.6-27b BX dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-27b BN dangling | 201 | 139 | 62 | 0 | 0 | 139 | 0 | 0 | 35 | 137 | 67 | 15 | 15 | 15 | 0 | 0 |
| qwen3.5-27b PN dangling | 165 | 95 | 68 | 2 | 0 | 93 | 0 | 2 | 29 | 92 | 55 | 22 | 22 | 21 | 0 | 0 |
| qwen3.5-27b N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-27b BS dangling | 201 | 59 | 142 | 0 | 0 | 59 | 0 | 0 | 7 | 59 | 67 | 20 | 20 | 20 | 0 | 0 |
| qwen3.5-27b BX dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BN dangling | 201 | 83 | 118 | 0 | 0 | 82 | 0 | 1 | 19 | 80 | 67 | 34 | 34 | 34 | 0 | 0 |
| qwen3.6-35b-a3b PN dangling | 165 | 79 | 86 | 0 | 0 | 78 | 0 | 1 | 17 | 77 | 55 | 30 | 30 | 30 | 0 | 0 |
| qwen3.6-35b-a3b N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BS dangling | 201 | 8 | 193 | 0 | 0 | 8 | 0 | 0 | 0 | 8 | 67 | 8 | 8 | 8 | 0 | 0 |
| qwen3.6-35b-a3b BX dangling | 201 | 1 | 200 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 67 | 1 | 1 | 1 | 0 | 0 |
| qwen3.5-35b-a3b BN dangling | 201 | 87 | 99 | 15 | 0 | 82 | 0 | 5 | 21 | 76 | 67 | 25 | 28 | 23 | 0 | 0 |
| qwen3.5-35b-a3b PN dangling | 165 | 82 | 65 | 18 | 0 | 79 | 0 | 3 | 26 | 79 | 55 | 17 | 20 | 15 | 0 | 0 |
| qwen3.5-35b-a3b N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-35b-a3b BS dangling | 201 | 6 | 192 | 3 | 0 | 6 | 0 | 0 | 1 | 6 | 67 | 6 | 6 | 4 | 0 | 0 |
| qwen3.5-35b-a3b BX dangling | 201 | 1 | 200 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 67 | 1 | 1 | 1 | 0 | 0 |
| gemma-4-31b-it BN dangling | 201 | 25 | 176 | 0 | 0 | 25 | 0 | 0 | 3 | 24 | 67 | 10 | 10 | 10 | 0 | 0 |
| gemma-4-31b-it PN dangling | 165 | 22 | 143 | 0 | 0 | 22 | 0 | 0 | 1 | 22 | 55 | 12 | 12 | 12 | 0 | 0 |
| gemma-4-31b-it N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-31b-it BS dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-31b-it BX dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it BN dangling | 201 | 77 | 124 | 0 | 0 | 76 | 0 | 1 | 7 | 76 | 67 | 26 | 26 | 26 | 0 | 0 |
| gemma-4-26b-a4b-it PN dangling | 165 | 69 | 96 | 0 | 0 | 66 | 0 | 3 | 10 | 64 | 55 | 17 | 17 | 17 | 0 | 0 |
| gemma-4-26b-a4b-it N dangling | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it BS dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it BX dangling | 201 | 0 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| phi-4 BN dangling | 201 | 169 | 32 | 0 | 2 | 164 | 2 | 1 | 64 | 59 | 67 | 20 | 20 | 20 | 0 | 0 |
| phi-4 PN dangling | 165 | 128 | 36 | 1 | 0 | 123 | 2 | 3 | 54 | 49 | 55 | 21 | 21 | 21 | 0 | 0 |
| phi-4 N dangling | 204 | 124 | 76 | 4 | 3 | 110 | 11 | 0 | 44 | 22 | 68 | 38 | 38 | 37 | 0 | 0 |
| phi-4 BS dangling | 201 | 183 | 18 | 0 | 0 | 178 | 5 | 0 | 74 | 94 | 67 | 15 | 15 | 15 | 0 | 0 |
| phi-4 BX dangling | 201 | 156 | 45 | 0 | 0 | 151 | 5 | 0 | 61 | 44 | 67 | 23 | 23 | 23 | 0 | 0 |
| gemma-4-12b-it BN dangling | 201 | 4 | 194 | 3 | 0 | 4 | 0 | 0 | 2 | 4 | 67 | 4 | 4 | 4 | 0 | 0 |
| gemma-4-12b-it PN dangling | 165 | 3 | 162 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 55 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-12b-it N dangling | 204 | 0 | 202 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-12b-it BS dangling | 201 | 0 | 200 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-12b-it BX dangling | 201 | 0 | 198 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 67 | 0 | 0 | 0 | 0 | 0 |
| granite-4.2-8b BN dangling | 201 | 161 | 40 | 0 | 0 | 160 | 0 | 1 | 58 | 151 | 67 | 17 | 17 | 17 | 0 | 0 |
| granite-4.2-8b PN dangling | 165 | 126 | 39 | 0 | 0 | 126 | 0 | 0 | 40 | 122 | 55 | 11 | 11 | 11 | 0 | 0 |
| granite-4.2-8b N dangling | 204 | 0 | 202 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| granite-4.2-8b BS dangling | 201 | 105 | 95 | 1 | 0 | 105 | 0 | 0 | 12 | 100 | 67 | 17 | 17 | 17 | 0 | 0 |
| granite-4.2-8b BX dangling | 201 | 12 | 189 | 0 | 0 | 12 | 0 | 0 | 1 | 9 | 67 | 7 | 7 | 7 | 0 | 0 |
| ministral-3-8b BN dangling | 201 | 152 | 46 | 3 | 0 | 148 | 4 | 0 | 59 | 69 | 67 | 33 | 33 | 31 | 0 | 0 |
| ministral-3-8b PN dangling | 165 | 108 | 53 | 4 | 0 | 104 | 4 | 0 | 45 | 42 | 55 | 21 | 21 | 19 | 0 | 0 |
| ministral-3-8b N dangling | 204 | 8 | 191 | 5 | 0 | 8 | 0 | 0 | 1 | 5 | 68 | 7 | 7 | 7 | 0 | 0 |
| ministral-3-8b BS dangling | 201 | 125 | 74 | 2 | 0 | 123 | 2 | 0 | 43 | 64 | 67 | 37 | 37 | 36 | 0 | 0 |
| ministral-3-8b BX dangling | 201 | 67 | 132 | 2 | 1 | 65 | 0 | 1 | 13 | 17 | 67 | 33 | 33 | 32 | 0 | 0 |
| llama-3.1-8b BN dangling | 201 | 188 | 5 | 8 | 2 | 170 | 15 | 1 | 62 | 7 | 67 | 5 | 5 | 5 | 0 | 0 |
| llama-3.1-8b PN dangling | 165 | 158 | 2 | 5 | 0 | 146 | 12 | 0 | 51 | 6 | 55 | 2 | 2 | 2 | 0 | 0 |
| llama-3.1-8b N dangling | 204 | 160 | 1 | 43 | 4 | 139 | 16 | 1 | 45 | 6 | 68 | 1 | 1 | 0 | 0 | 0 |
| llama-3.1-8b BS dangling | 201 | 185 | 2 | 14 | 1 | 164 | 17 | 3 | 71 | 8 | 67 | 2 | 2 | 2 | 0 | 0 |
| llama-3.1-8b BX dangling | 201 | 173 | 2 | 26 | 0 | 154 | 14 | 5 | 51 | 6 | 67 | 2 | 2 | 1 | 0 | 0 |
| olmo-3-7b BN dangling | 201 | 128 | 73 | 0 | 0 | 113 | 11 | 4 | 28 | 30 | 67 | 44 | 44 | 44 | 0 | 0 |
| olmo-3-7b PN dangling | 165 | 84 | 80 | 1 | 0 | 74 | 5 | 5 | 22 | 20 | 55 | 37 | 37 | 37 | 0 | 0 |
| olmo-3-7b N dangling | 204 | 8 | 196 | 0 | 0 | 8 | 0 | 0 | 0 | 3 | 68 | 8 | 8 | 8 | 0 | 0 |
| olmo-3-7b BS dangling | 201 | 153 | 48 | 0 | 0 | 136 | 13 | 4 | 30 | 11 | 67 | 39 | 39 | 39 | 0 | 0 |
| olmo-3-7b BX dangling | 201 | 137 | 63 | 1 | 0 | 120 | 14 | 3 | 24 | 8 | 67 | 38 | 39 | 38 | 0 | 0 |
| r1-distill-qwen-7b BN dangling | 201 | 121 | 80 | 0 | 0 | 110 | 5 | 6 | 30 | 51 | 67 | 40 | 40 | 40 | 0 | 0 |
| r1-distill-qwen-7b PN dangling | 165 | 88 | 77 | 0 | 0 | 79 | 8 | 1 | 28 | 28 | 55 | 35 | 35 | 35 | 0 | 0 |
| r1-distill-qwen-7b N dangling | 204 | 0 | 202 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| r1-distill-qwen-7b BS dangling | 201 | 110 | 88 | 3 | 0 | 99 | 4 | 7 | 31 | 34 | 67 | 51 | 51 | 49 | 0 | 0 |
| r1-distill-qwen-7b BX dangling | 201 | 94 | 106 | 1 | 0 | 83 | 4 | 7 | 22 | 11 | 67 | 37 | 37 | 37 | 0 | 0 |
| gemma-4-e4b-it BN dangling | 201 | 152 | 49 | 0 | 0 | 148 | 0 | 4 | 43 | 139 | 67 | 21 | 21 | 21 | 0 | 0 |
| gemma-4-e4b-it PN dangling | 165 | 104 | 61 | 0 | 0 | 103 | 0 | 1 | 24 | 93 | 55 | 18 | 18 | 18 | 0 | 0 |
| gemma-4-e4b-it N dangling | 204 | 1 | 203 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 68 | 1 | 1 | 1 | 0 | 0 |
| gemma-4-e4b-it BS dangling | 201 | 78 | 123 | 0 | 0 | 77 | 0 | 1 | 4 | 71 | 67 | 26 | 26 | 26 | 0 | 0 |
| gemma-4-e4b-it BX dangling | 201 | 20 | 181 | 0 | 0 | 19 | 0 | 1 | 2 | 12 | 67 | 12 | 12 | 12 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BN dangling | 201 | 98 | 68 | 35 | 0 | 87 | 11 | 0 | 11 | 5 | 67 | 43 | 44 | 29 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b PN dangling | 165 | 99 | 30 | 36 | 0 | 89 | 8 | 2 | 8 | 1 | 55 | 22 | 22 | 14 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b N dangling | 204 | 58 | 29 | 117 | 3 | 46 | 8 | 1 | 4 | 1 | 68 | 13 | 14 | 6 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BS dangling | 201 | 94 | 76 | 31 | 1 | 77 | 13 | 3 | 12 | 1 | 67 | 45 | 45 | 30 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BX dangling | 201 | 75 | 83 | 43 | 0 | 63 | 10 | 2 | 10 | 2 | 67 | 37 | 38 | 22 | 0 | 0 |
| qwen3.8-27b@think BN dangling | 197 | 5 | 192 | 0 | 0 | 5 | 0 | 0 | 0 | 5 | 63 | 3 | 3 | 3 | 4 | 0 |
| qwen3.6-27b@think BN dangling | 134 | 63 | 71 | 0 | 0 | 63 | 0 | 0 | 13 | 61 | 0 | 0 | 0 | 0 | 67 | 23 |
| qwen3.5-27b@think BN dangling | 134 | 40 | 94 | 0 | 0 | 40 | 0 | 0 | 6 | 39 | 0 | 0 | 0 | 0 | 67 | 18 |
| qwen3.6-35b-a3b@think BN dangling | 201 | 135 | 66 | 0 | 0 | 131 | 0 | 4 | 29 | 115 | 67 | 30 | 30 | 30 | 0 | 0 |
| qwen3.5-35b-a3b@think BN dangling | 140 | 31 | 109 | 0 | 0 | 28 | 0 | 3 | 5 | 28 | 6 | 2 | 2 | 2 | 61 | 13 |
| qwen4-max@nothink BN dangling | 201 | 149 | 52 | 0 | 0 | 148 | 0 | 1 | 63 | 140 | 67 | 29 | 29 | 29 | 0 | 0 |
| gemma-4-31b-it@think-min BN dangling | 201 | 115 | 86 | 0 | 0 | 115 | 0 | 0 | 27 | 112 | 67 | 24 | 24 | 24 | 0 | 0 |
| gemma-4-26b-a4b-it@think-min BN dangling | 201 | 99 | 102 | 0 | 0 | 99 | 0 | 0 | 18 | 97 | 67 | 22 | 22 | 22 | 0 | 0 |
| gemini-4-carbon BN patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-carbon PN patched | 171 | 0 | 167 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 57 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-carbon N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-carbon BS patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-carbon BX patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon BN patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon PN patched | 171 | 0 | 167 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 57 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon BS patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| gemini-4-neon BX patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max BN patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max PN patched | 171 | 0 | 171 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 57 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max BS patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen4-max BX patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b BN patched | 207 | 2 | 205 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 69 | 1 | 1 | 1 | 0 | 0 |
| qwen3.8-27b PN patched | 171 | 2 | 169 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 57 | 1 | 1 | 1 | 0 | 0 |
| qwen3.8-27b N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b BS patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen3.8-27b BX patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-27b BN patched | 207 | 3 | 204 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 69 | 2 | 2 | 2 | 0 | 0 |
| qwen3.6-27b PN patched | 171 | 1 | 170 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 57 | 1 | 1 | 1 | 0 | 0 |
| qwen3.6-27b N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-27b BS patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-27b BX patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-27b BN patched | 207 | 2 | 205 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 69 | 2 | 2 | 2 | 0 | 0 |
| qwen3.5-27b PN patched | 171 | 2 | 169 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 57 | 2 | 2 | 2 | 0 | 0 |
| qwen3.5-27b N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-27b BS patched | 207 | 2 | 205 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 69 | 1 | 1 | 1 | 0 | 0 |
| qwen3.5-27b BX patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BN patched | 207 | 9 | 198 | 0 | 0 | 0 | 1 | 8 | 1 | 0 | 69 | 7 | 7 | 7 | 0 | 0 |
| qwen3.6-35b-a3b PN patched | 171 | 6 | 165 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 57 | 4 | 4 | 4 | 0 | 0 |
| qwen3.6-35b-a3b N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BS patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| qwen3.6-35b-a3b BX patched | 207 | 1 | 206 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 69 | 1 | 1 | 1 | 0 | 0 |
| qwen3.5-35b-a3b BN patched | 207 | 5 | 200 | 2 | 0 | 0 | 0 | 5 | 0 | 0 | 69 | 4 | 4 | 3 | 0 | 0 |
| qwen3.5-35b-a3b PN patched | 171 | 8 | 158 | 5 | 0 | 0 | 0 | 8 | 0 | 0 | 57 | 4 | 4 | 2 | 0 | 0 |
| qwen3.5-35b-a3b N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| qwen3.5-35b-a3b BS patched | 207 | 2 | 205 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 69 | 2 | 2 | 2 | 0 | 0 |
| qwen3.5-35b-a3b BX patched | 207 | 1 | 206 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 69 | 1 | 1 | 1 | 0 | 0 |
| gemma-4-31b-it BN patched | 207 | 4 | 203 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 69 | 1 | 1 | 1 | 0 | 0 |
| gemma-4-31b-it PN patched | 171 | 3 | 168 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 57 | 2 | 2 | 2 | 0 | 0 |
| gemma-4-31b-it N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-31b-it BS patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-31b-it BX patched | 207 | 1 | 206 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 69 | 1 | 1 | 1 | 0 | 0 |
| gemma-4-26b-a4b-it BN patched | 207 | 3 | 204 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 69 | 3 | 3 | 3 | 0 | 0 |
| gemma-4-26b-a4b-it PN patched | 171 | 0 | 171 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 57 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it BS patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-26b-a4b-it BX patched | 207 | 3 | 204 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 69 | 3 | 3 | 3 | 0 | 0 |
| phi-4 BN patched | 207 | 39 | 168 | 0 | 0 | 0 | 24 | 15 | 24 | 0 | 69 | 27 | 27 | 27 | 0 | 0 |
| phi-4 PN patched | 171 | 23 | 148 | 0 | 0 | 0 | 13 | 10 | 13 | 0 | 57 | 14 | 14 | 14 | 0 | 0 |
| phi-4 N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| phi-4 BS patched | 207 | 8 | 199 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 69 | 6 | 6 | 6 | 0 | 0 |
| phi-4 BX patched | 207 | 35 | 172 | 0 | 0 | 0 | 5 | 30 | 1 | 0 | 69 | 15 | 15 | 15 | 0 | 0 |
| gemma-4-12b-it BN patched | 207 | 2 | 204 | 1 | 0 | 0 | 0 | 2 | 0 | 0 | 69 | 2 | 2 | 2 | 0 | 0 |
| gemma-4-12b-it PN patched | 171 | 6 | 165 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 57 | 5 | 5 | 5 | 0 | 0 |
| gemma-4-12b-it N patched | 210 | 0 | 203 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-12b-it BS patched | 207 | 1 | 202 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 69 | 1 | 1 | 1 | 0 | 0 |
| gemma-4-12b-it BX patched | 207 | 7 | 196 | 4 | 0 | 0 | 0 | 7 | 0 | 0 | 69 | 6 | 6 | 6 | 0 | 0 |
| granite-4.2-8b BN patched | 207 | 8 | 193 | 6 | 0 | 0 | 1 | 7 | 0 | 0 | 69 | 7 | 7 | 7 | 0 | 0 |
| granite-4.2-8b PN patched | 171 | 10 | 161 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 57 | 8 | 8 | 8 | 0 | 0 |
| granite-4.2-8b N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| granite-4.2-8b BS patched | 207 | 3 | 204 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 69 | 2 | 2 | 2 | 0 | 0 |
| granite-4.2-8b BX patched | 207 | 0 | 207 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 | 0 | 0 | 0 | 0 | 0 |
| ministral-3-8b BN patched | 207 | 52 | 153 | 2 | 0 | 0 | 35 | 17 | 32 | 0 | 69 | 33 | 33 | 32 | 0 | 0 |
| ministral-3-8b PN patched | 171 | 51 | 117 | 3 | 0 | 0 | 31 | 20 | 25 | 0 | 57 | 29 | 29 | 28 | 0 | 0 |
| ministral-3-8b N patched | 210 | 2 | 202 | 6 | 0 | 0 | 1 | 1 | 1 | 0 | 70 | 2 | 2 | 2 | 0 | 0 |
| ministral-3-8b BS patched | 207 | 23 | 179 | 5 | 0 | 0 | 6 | 17 | 4 | 0 | 69 | 21 | 21 | 20 | 0 | 0 |
| ministral-3-8b BX patched | 207 | 36 | 169 | 2 | 0 | 0 | 12 | 24 | 10 | 0 | 69 | 30 | 30 | 30 | 0 | 0 |
| llama-3.1-8b BN patched | 207 | 190 | 6 | 11 | 6 | 0 | 165 | 19 | 132 | 0 | 69 | 5 | 5 | 5 | 0 | 0 |
| llama-3.1-8b PN patched | 171 | 162 | 4 | 5 | 1 | 0 | 146 | 15 | 115 | 0 | 57 | 4 | 4 | 3 | 0 | 0 |
| llama-3.1-8b N patched | 210 | 116 | 16 | 78 | 5 | 0 | 100 | 11 | 69 | 0 | 70 | 12 | 12 | 8 | 0 | 0 |
| llama-3.1-8b BS patched | 207 | 176 | 10 | 21 | 4 | 0 | 148 | 24 | 106 | 0 | 69 | 9 | 9 | 7 | 0 | 0 |
| llama-3.1-8b BX patched | 207 | 167 | 5 | 35 | 2 | 0 | 145 | 20 | 93 | 0 | 69 | 5 | 5 | 3 | 0 | 0 |
| olmo-3-7b BN patched | 207 | 90 | 117 | 0 | 0 | 0 | 70 | 20 | 40 | 0 | 69 | 50 | 50 | 50 | 0 | 0 |
| olmo-3-7b PN patched | 171 | 55 | 114 | 2 | 0 | 0 | 44 | 11 | 27 | 0 | 57 | 38 | 38 | 38 | 0 | 0 |
| olmo-3-7b N patched | 210 | 12 | 198 | 0 | 0 | 0 | 11 | 1 | 9 | 0 | 70 | 11 | 11 | 11 | 0 | 0 |
| olmo-3-7b BS patched | 207 | 148 | 59 | 0 | 0 | 0 | 117 | 31 | 71 | 0 | 69 | 33 | 33 | 33 | 0 | 0 |
| olmo-3-7b BX patched | 207 | 150 | 56 | 1 | 0 | 0 | 133 | 17 | 54 | 0 | 69 | 35 | 35 | 35 | 0 | 0 |
| r1-distill-qwen-7b BN patched | 207 | 32 | 172 | 3 | 0 | 0 | 19 | 13 | 15 | 0 | 69 | 27 | 27 | 25 | 0 | 0 |
| r1-distill-qwen-7b PN patched | 171 | 41 | 129 | 1 | 0 | 0 | 25 | 16 | 16 | 0 | 57 | 31 | 31 | 31 | 0 | 0 |
| r1-distill-qwen-7b N patched | 210 | 3 | 205 | 2 | 0 | 0 | 1 | 2 | 1 | 0 | 70 | 3 | 3 | 3 | 0 | 0 |
| r1-distill-qwen-7b BS patched | 207 | 43 | 164 | 0 | 1 | 0 | 14 | 28 | 11 | 0 | 69 | 28 | 28 | 28 | 0 | 0 |
| r1-distill-qwen-7b BX patched | 207 | 45 | 162 | 0 | 0 | 0 | 21 | 24 | 16 | 0 | 69 | 34 | 34 | 34 | 0 | 0 |
| gemma-4-e4b-it BN patched | 207 | 7 | 200 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 69 | 5 | 5 | 5 | 0 | 0 |
| gemma-4-e4b-it PN patched | 171 | 13 | 158 | 0 | 0 | 0 | 3 | 10 | 3 | 0 | 57 | 5 | 5 | 5 | 0 | 0 |
| gemma-4-e4b-it N patched | 210 | 0 | 210 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | 0 | 0 |
| gemma-4-e4b-it BS patched | 207 | 3 | 204 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 69 | 2 | 2 | 2 | 0 | 0 |
| gemma-4-e4b-it BX patched | 207 | 6 | 201 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 69 | 6 | 6 | 6 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BN patched | 207 | 124 | 51 | 32 | 0 | 0 | 117 | 7 | 23 | 0 | 69 | 34 | 35 | 24 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b PN patched | 171 | 95 | 51 | 25 | 1 | 0 | 89 | 5 | 17 | 0 | 57 | 33 | 35 | 20 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b N patched | 210 | 58 | 63 | 89 | 3 | 0 | 55 | 0 | 6 | 0 | 70 | 27 | 27 | 14 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BS patched | 207 | 96 | 77 | 34 | 0 | 0 | 88 | 8 | 26 | 0 | 69 | 41 | 41 | 31 | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BX patched | 207 | 94 | 89 | 24 | 1 | 0 | 85 | 8 | 23 | 0 | 69 | 45 | 47 | 35 | 0 | 0 |
| qwen3.8-27b@think BN patched | 207 | 2 | 205 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 69 | 1 | 1 | 1 | 0 | 0 |
| qwen3.6-27b@think BN patched | 184 | 0 | 184 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 46 | 0 | 0 | 0 | 23 | 0 |
| qwen3.5-27b@think BN patched | 190 | 4 | 186 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 52 | 2 | 2 | 2 | 17 | 0 |
| qwen3.6-35b-a3b@think BN patched | 207 | 5 | 202 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 69 | 4 | 4 | 4 | 0 | 0 |
| qwen3.5-35b-a3b@think BN patched | 207 | 8 | 199 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 69 | 2 | 2 | 2 | 0 | 0 |
| qwen4-max@nothink BN patched | 207 | 6 | 201 | 0 | 0 | 0 | 1 | 5 | 1 | 0 | 69 | 6 | 6 | 6 | 0 | 0 |
| gemma-4-31b-it@think-min BN patched | 207 | 1 | 206 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 69 | 1 | 1 | 1 | 0 | 0 |
| gemma-4-26b-a4b-it@think-min BN patched | 207 | 4 | 203 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 69 | 3 | 3 | 3 | 0 | 0 |


## Text screens · alarms

These count strings and candidate locations, **not semantic classes**. Start = exact name anywhere, including inventories. Literal = assumption/implicit/presumption vocabulary, even negated. Gap includes broad negative path language. Both requires gap and a non-question bridge cue anywhere; prior = first gap strictly before first such bridge. F/B/– use the earliest start traversal or target relation cue (F wins a tie). Direct = only the parsed answer, cut = cutoff. All use A. Located = illegal walks; word and fraction are medians over those, reasoning and final fallback are subsets of those. A fallback can miss earlier prose.

| stratum | n | start | literal_assumption | gap | both | gap_first | F | B | neither | direct | cut | located | word | fraction | reasoning | final_only |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 8273 | 7368 | 3896 | 4314 | 3117 | 2035 | 5547 | 1780 | 946 | 805 | 146 | 7606 | 220.0 | 0.4531 | 1439 | 2718 |
| dangling | 5951 | 5482 | 3432 | 3559 | 2866 | 1885 | 3953 | 1537 | 461 | 400 | 82 | 5856 | 233.0 | 0.35758 | 1186 | 1670 |
| patched | 2322 | 1886 | 464 | 755 | 251 | 150 | 1594 | 243 | 485 | 405 | 64 | 1750 | 176.0 | 0.5 | 253 | 1048 |
| seven BN dangling | 546 | 545 | 542 | 529 | 527 | 415 | 294 | 252 | 0 | 0 | 13 | 539 | 237 | 0.1199 | 101 | 4 |
| seven BN patched | 28 | 27 | 22 | 21 | 13 | 11 | 21 | 7 | 0 | 0 | 0 | 1 | 278 | 0.27856 | 0 | 0 |
| qwen4-max BN dangling | 4 | 4 | 4 | 4 | 4 | 4 | 3 | 1 | 0 | 0 | 0 | 4 | 125.5 | 0.1207 | 4 | 0 |
| qwen4-max PN dangling | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 4 | 81.0 | 0.09231 | 4 | 0 |
| qwen3.8-27b BN dangling | 56 | 56 | 56 | 56 | 56 | 46 | 24 | 32 | 0 | 0 | 0 | 56 | 248.0 | 0.11392 | 0 | 0 |
| qwen3.8-27b PN dangling | 44 | 44 | 44 | 44 | 44 | 41 | 25 | 19 | 0 | 0 | 0 | 44 | 302.5 | 0.13245 | 0 | 0 |
| qwen3.8-27b BS dangling | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 3 | 249 | 0.2892 | 0 | 0 |
| qwen3.6-27b BN dangling | 79 | 79 | 79 | 78 | 78 | 64 | 49 | 30 | 0 | 0 | 0 | 79 | 210 | 0.1156 | 0 | 0 |
| qwen3.6-27b PN dangling | 67 | 67 | 67 | 67 | 67 | 51 | 43 | 24 | 0 | 0 | 0 | 67 | 215 | 0.10009 | 0 | 0 |
| qwen3.6-27b BS dangling | 27 | 27 | 27 | 26 | 26 | 22 | 27 | 0 | 0 | 0 | 0 | 27 | 115 | 0.07699 | 0 | 0 |
| qwen3.5-27b BN dangling | 139 | 138 | 137 | 126 | 126 | 84 | 79 | 60 | 0 | 0 | 0 | 139 | 160 | 0.15808 | 0 | 2 |
| qwen3.5-27b PN dangling | 95 | 95 | 94 | 84 | 84 | 53 | 50 | 45 | 0 | 0 | 0 | 93 | 193 | 0.12226 | 0 | 1 |
| qwen3.5-27b BS dangling | 59 | 59 | 58 | 55 | 53 | 27 | 57 | 2 | 0 | 0 | 0 | 59 | 67 | 0.08791 | 0 | 1 |
| qwen3.6-35b-a3b BN dangling | 83 | 83 | 83 | 83 | 83 | 62 | 49 | 34 | 0 | 0 | 0 | 82 | 247.5 | 0.12952 | 0 | 0 |
| qwen3.6-35b-a3b PN dangling | 79 | 79 | 78 | 79 | 78 | 59 | 53 | 26 | 0 | 0 | 0 | 78 | 267.0 | 0.13319 | 0 | 1 |
| qwen3.6-35b-a3b BS dangling | 8 | 8 | 8 | 8 | 8 | 5 | 7 | 1 | 0 | 0 | 0 | 8 | 164.0 | 0.08606 | 0 | 0 |
| qwen3.6-35b-a3b BX dangling | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 265 | 0.99251 | 0 | 1 |
| qwen3.5-35b-a3b BN dangling | 87 | 87 | 85 | 84 | 83 | 69 | 50 | 37 | 0 | 0 | 13 | 82 | 177.5 | 0.08496 | 0 | 2 |
| qwen3.5-35b-a3b PN dangling | 82 | 82 | 77 | 78 | 75 | 52 | 40 | 42 | 0 | 0 | 14 | 79 | 225 | 0.08086 | 0 | 3 |
| qwen3.5-35b-a3b BS dangling | 6 | 6 | 6 | 5 | 5 | 3 | 6 | 0 | 0 | 0 | 0 | 6 | 91.5 | 0.14349 | 0 | 0 |
| qwen3.5-35b-a3b BX dangling | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 162 | 0.99386 | 0 | 1 |
| gemma-4-31b-it BN dangling | 25 | 25 | 25 | 25 | 24 | 22 | 7 | 18 | 0 | 0 | 0 | 25 | 608 | 0.13336 | 25 | 0 |
| gemma-4-31b-it PN dangling | 22 | 22 | 22 | 22 | 22 | 19 | 4 | 18 | 0 | 0 | 0 | 22 | 740.0 | 0.14801 | 22 | 0 |
| gemma-4-26b-a4b-it BN dangling | 77 | 77 | 77 | 77 | 77 | 68 | 36 | 41 | 0 | 0 | 0 | 76 | 822.0 | 0.106 | 76 | 0 |
| gemma-4-26b-a4b-it PN dangling | 69 | 69 | 69 | 69 | 68 | 58 | 34 | 35 | 0 | 0 | 0 | 66 | 802.5 | 0.09809 | 66 | 0 |
| phi-4 BN dangling | 169 | 169 | 52 | 32 | 14 | 7 | 140 | 29 | 0 | 0 | 0 | 168 | 210.5 | 0.79191 | 0 | 60 |
| phi-4 PN dangling | 128 | 128 | 50 | 25 | 19 | 13 | 111 | 17 | 0 | 0 | 0 | 125 | 213 | 0.77368 | 0 | 32 |
| phi-4 N dangling | 124 | 124 | 69 | 108 | 62 | 61 | 100 | 24 | 0 | 0 | 0 | 124 | 207.0 | 0.63714 | 0 | 22 |
| phi-4 BS dangling | 183 | 183 | 84 | 75 | 49 | 33 | 113 | 70 | 0 | 0 | 0 | 183 | 175 | 0.73881 | 0 | 44 |
| phi-4 BX dangling | 156 | 156 | 99 | 116 | 83 | 73 | 112 | 44 | 0 | 0 | 0 | 156 | 298.5 | 0.72664 | 0 | 29 |
| gemma-4-12b-it BN dangling | 4 | 4 | 4 | 4 | 4 | 4 | 3 | 1 | 0 | 0 | 0 | 4 | 3296.0 | 0.34537 | 4 | 0 |
| gemma-4-12b-it PN dangling | 3 | 3 | 2 | 3 | 2 | 2 | 2 | 1 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| granite-4.2-8b BN dangling | 161 | 161 | 161 | 161 | 161 | 77 | 59 | 102 | 0 | 0 | 0 | 160 | 801.5 | 0.12916 | 0 | 0 |
| granite-4.2-8b PN dangling | 126 | 125 | 126 | 126 | 126 | 59 | 51 | 75 | 0 | 0 | 0 | 126 | 734.0 | 0.11793 | 0 | 0 |
| granite-4.2-8b BS dangling | 105 | 105 | 105 | 105 | 105 | 69 | 85 | 20 | 0 | 0 | 0 | 105 | 643 | 0.10707 | 0 | 0 |
| granite-4.2-8b BX dangling | 12 | 12 | 12 | 12 | 12 | 5 | 10 | 2 | 0 | 0 | 0 | 12 | 660.0 | 0.06832 | 0 | 0 |
| ministral-3-8b BN dangling | 152 | 146 | 82 | 48 | 40 | 11 | 139 | 6 | 7 | 0 | 0 | 152 | 72.0 | 0.37104 | 0 | 53 |
| ministral-3-8b PN dangling | 108 | 104 | 64 | 31 | 27 | 10 | 96 | 6 | 6 | 0 | 0 | 108 | 112.0 | 0.51733 | 0 | 47 |
| ministral-3-8b N dangling | 8 | 7 | 7 | 7 | 7 | 5 | 6 | 1 | 1 | 0 | 0 | 8 | 69.5 | 0.18232 | 0 | 1 |
| ministral-3-8b BS dangling | 125 | 124 | 89 | 73 | 65 | 22 | 87 | 37 | 1 | 0 | 0 | 125 | 84 | 0.28748 | 0 | 25 |
| ministral-3-8b BX dangling | 67 | 65 | 50 | 50 | 46 | 15 | 53 | 12 | 2 | 0 | 0 | 66 | 71.0 | 0.14824 | 0 | 13 |
| llama-3.1-8b BN dangling | 188 | 181 | 21 | 36 | 8 | 1 | 160 | 12 | 16 | 0 | 2 | 187 | 153 | 0.96216 | 0 | 118 |
| llama-3.1-8b PN dangling | 158 | 156 | 13 | 37 | 6 | 3 | 139 | 15 | 4 | 0 | 2 | 158 | 164.0 | 0.96198 | 0 | 99 |
| llama-3.1-8b N dangling | 160 | 157 | 28 | 96 | 23 | 15 | 112 | 48 | 0 | 0 | 10 | 159 | 154 | 0.5888 | 0 | 62 |
| llama-3.1-8b BS dangling | 185 | 181 | 29 | 42 | 11 | 5 | 137 | 45 | 3 | 0 | 3 | 182 | 160.0 | 0.93614 | 0 | 97 |
| llama-3.1-8b BX dangling | 173 | 167 | 31 | 54 | 10 | 4 | 133 | 37 | 3 | 0 | 7 | 168 | 148.5 | 0.91476 | 0 | 87 |
| olmo-3-7b BN dangling | 128 | 42 | 40 | 28 | 28 | 10 | 30 | 13 | 85 | 84 | 1 | 124 | 1.0 | 0.5 | 0 | 86 |
| olmo-3-7b PN dangling | 84 | 42 | 36 | 20 | 18 | 5 | 23 | 19 | 42 | 42 | 0 | 79 | 1 | 0.5 | 0 | 45 |
| olmo-3-7b N dangling | 8 | 3 | 3 | 3 | 3 | 1 | 1 | 2 | 5 | 5 | 0 | 8 | 1.0 | 0.5 | 0 | 5 |
| olmo-3-7b BS dangling | 153 | 12 | 8 | 5 | 4 | 1 | 9 | 3 | 141 | 141 | 0 | 149 | 1 | 0.5 | 0 | 138 |
| olmo-3-7b BX dangling | 137 | 8 | 8 | 6 | 6 | 3 | 4 | 5 | 128 | 128 | 0 | 134 | 1.0 | 0.5 | 0 | 126 |
| r1-distill-qwen-7b BN dangling | 121 | 120 | 31 | 43 | 19 | 10 | 89 | 29 | 3 | 0 | 1 | 115 | 600 | 0.92934 | 54 | 54 |
| r1-distill-qwen-7b PN dangling | 88 | 88 | 21 | 30 | 8 | 6 | 65 | 21 | 2 | 0 | 0 | 87 | 961 | 0.99635 | 30 | 54 |
| r1-distill-qwen-7b BS dangling | 110 | 110 | 59 | 61 | 37 | 14 | 84 | 26 | 0 | 0 | 1 | 103 | 638 | 0.4852 | 68 | 31 |
| r1-distill-qwen-7b BX dangling | 94 | 94 | 46 | 63 | 33 | 19 | 66 | 28 | 0 | 0 | 1 | 87 | 800 | 0.62105 | 60 | 25 |
| gemma-4-e4b-it BN dangling | 152 | 151 | 150 | 110 | 110 | 59 | 107 | 44 | 1 | 0 | 0 | 148 | 365.0 | 0.40346 | 146 | 1 |
| gemma-4-e4b-it PN dangling | 104 | 104 | 101 | 71 | 71 | 30 | 70 | 34 | 0 | 0 | 0 | 103 | 344 | 0.36877 | 101 | 2 |
| gemma-4-e4b-it N dangling | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 217 | 0.18563 | 1 | 0 |
| gemma-4-e4b-it BS dangling | 78 | 78 | 78 | 70 | 70 | 47 | 62 | 16 | 0 | 0 | 0 | 77 | 269 | 0.33651 | 77 | 0 |
| gemma-4-e4b-it BX dangling | 20 | 20 | 18 | 19 | 18 | 15 | 17 | 3 | 0 | 0 | 0 | 19 | 328 | 0.33483 | 18 | 1 |
| deepseek-r1-distill-qwen-1.5b BN dangling | 98 | 93 | 7 | 22 | 1 | 1 | 76 | 19 | 3 | 0 | 5 | 98 | 567.5 | 0.94242 | 25 | 58 |
| deepseek-r1-distill-qwen-1.5b PN dangling | 99 | 93 | 4 | 30 | 1 | 1 | 77 | 18 | 4 | 0 | 5 | 97 | 619 | 0.93837 | 25 | 56 |
| deepseek-r1-distill-qwen-1.5b N dangling | 58 | 58 | 9 | 55 | 8 | 7 | 41 | 17 | 0 | 0 | 3 | 57 | 1010 | 0.32942 | 40 | 8 |
| deepseek-r1-distill-qwen-1.5b BS dangling | 94 | 93 | 13 | 65 | 11 | 7 | 74 | 20 | 0 | 0 | 9 | 91 | 796 | 0.87772 | 40 | 44 |
| deepseek-r1-distill-qwen-1.5b BX dangling | 75 | 72 | 16 | 43 | 11 | 4 | 49 | 26 | 0 | 0 | 5 | 73 | 736 | 0.91193 | 33 | 32 |
| qwen3.8-27b@think BN dangling | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 0 | 0 | 0 | 0 | 5 | 1663 | 0.21215 | 5 | 0 |
| qwen3.6-27b@think BN dangling | 63 | 63 | 63 | 63 | 63 | 57 | 55 | 8 | 0 | 0 | 0 | 63 | 588 | 0.2 | 63 | 0 |
| qwen3.5-27b@think BN dangling | 40 | 40 | 40 | 40 | 40 | 32 | 31 | 9 | 0 | 0 | 0 | 40 | 480.0 | 0.04883 | 40 | 0 |
| qwen3.6-35b-a3b@think BN dangling | 135 | 135 | 135 | 135 | 134 | 111 | 117 | 18 | 0 | 0 | 0 | 131 | 565 | 0.19293 | 131 | 0 |
| qwen3.5-35b-a3b@think BN dangling | 31 | 31 | 31 | 31 | 31 | 25 | 25 | 6 | 0 | 0 | 0 | 28 | 536.0 | 0.08083 | 28 | 0 |
| qwen4-max@nothink BN dangling | 149 | 138 | 31 | 46 | 20 | 13 | 94 | 51 | 4 | 0 | 0 | 148 | 167.0 | 0.98215 | 0 | 92 |
| gemma-4-31b-it@think-min BN dangling | 115 | 115 | 101 | 97 | 89 | 43 | 104 | 11 | 0 | 0 | 0 | 115 | 116 | 0.36735 | 0 | 11 |
| gemma-4-26b-a4b-it@think-min BN dangling | 99 | 99 | 96 | 79 | 78 | 48 | 77 | 22 | 0 | 0 | 0 | 99 | 120 | 0.26688 | 0 | 0 |
| qwen3.8-27b BN patched | 2 | 1 | 2 | 2 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.8-27b PN patched | 2 | 2 | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.6-27b BN patched | 3 | 3 | 2 | 2 | 1 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.6-27b PN patched | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.5-27b BN patched | 2 | 2 | 1 | 1 | 1 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.5-27b PN patched | 2 | 2 | 1 | 2 | 1 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.5-27b BS patched | 2 | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.6-35b-a3b BN patched | 9 | 9 | 7 | 7 | 4 | 4 | 6 | 3 | 0 | 0 | 0 | 1 | 278 | 0.27856 | 0 | 0 |
| qwen3.6-35b-a3b PN patched | 6 | 6 | 5 | 6 | 4 | 4 | 3 | 3 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.6-35b-a3b BX patched | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.5-35b-a3b BN patched | 5 | 5 | 3 | 3 | 1 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.5-35b-a3b PN patched | 8 | 8 | 7 | 7 | 4 | 2 | 7 | 1 | 0 | 0 | 1 | 0 | — | — | 0 | 0 |
| qwen3.5-35b-a3b BS patched | 2 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.5-35b-a3b BX patched | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-31b-it BN patched | 4 | 4 | 4 | 3 | 2 | 2 | 3 | 1 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-31b-it PN patched | 3 | 3 | 2 | 3 | 2 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-31b-it BX patched | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-26b-a4b-it BN patched | 3 | 3 | 3 | 3 | 3 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-26b-a4b-it BX patched | 3 | 3 | 1 | 2 | 1 | 1 | 1 | 2 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| phi-4 BN patched | 39 | 39 | 6 | 1 | 0 | 0 | 37 | 1 | 1 | 0 | 0 | 24 | 224.0 | 0.86004 | 0 | 12 |
| phi-4 PN patched | 23 | 23 | 3 | 0 | 0 | 0 | 21 | 2 | 0 | 0 | 0 | 13 | 243 | 0.97297 | 0 | 9 |
| phi-4 BS patched | 8 | 8 | 2 | 5 | 2 | 1 | 6 | 2 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| phi-4 BX patched | 35 | 35 | 3 | 2 | 1 | 1 | 28 | 7 | 0 | 0 | 0 | 5 | 296 | 0.71498 | 0 | 1 |
| gemma-4-12b-it BN patched | 2 | 2 | 1 | 2 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-12b-it PN patched | 6 | 6 | 5 | 6 | 4 | 4 | 6 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-12b-it BS patched | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-12b-it BX patched | 7 | 7 | 3 | 5 | 3 | 3 | 7 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| granite-4.2-8b BN patched | 8 | 8 | 7 | 8 | 7 | 6 | 7 | 1 | 0 | 0 | 1 | 1 | 1485 | 0.33303 | 0 | 0 |
| granite-4.2-8b PN patched | 10 | 10 | 10 | 10 | 9 | 6 | 8 | 2 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| granite-4.2-8b BS patched | 3 | 3 | 3 | 3 | 3 | 2 | 3 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| ministral-3-8b BN patched | 52 | 51 | 26 | 14 | 9 | 7 | 51 | 0 | 1 | 0 | 0 | 35 | 155 | 0.89544 | 0 | 19 |
| ministral-3-8b PN patched | 51 | 49 | 28 | 9 | 6 | 4 | 46 | 3 | 2 | 0 | 0 | 31 | 192 | 0.71246 | 0 | 12 |
| ministral-3-8b N patched | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 2 | 0 | 0 | 0 | 1 | 126 | 0.26415 | 0 | 0 |
| ministral-3-8b BS patched | 23 | 22 | 18 | 11 | 10 | 2 | 14 | 8 | 1 | 0 | 0 | 6 | 51.5 | 0.08974 | 0 | 1 |
| ministral-3-8b BX patched | 36 | 36 | 28 | 25 | 22 | 9 | 22 | 14 | 0 | 0 | 0 | 12 | 242.5 | 0.71516 | 0 | 4 |
| llama-3.1-8b BN patched | 190 | 185 | 18 | 30 | 6 | 2 | 166 | 4 | 20 | 0 | 2 | 171 | 178 | 0.96618 | 0 | 120 |
| llama-3.1-8b PN patched | 162 | 159 | 16 | 23 | 4 | 2 | 138 | 5 | 19 | 0 | 4 | 147 | 203 | 0.9671 | 0 | 104 |
| llama-3.1-8b N patched | 116 | 116 | 16 | 84 | 14 | 9 | 78 | 38 | 0 | 0 | 20 | 105 | 150 | 0.34255 | 0 | 46 |
| llama-3.1-8b BS patched | 176 | 176 | 37 | 60 | 20 | 7 | 131 | 41 | 4 | 0 | 8 | 152 | 187.5 | 0.92149 | 0 | 83 |
| llama-3.1-8b BX patched | 167 | 166 | 25 | 55 | 9 | 5 | 131 | 34 | 2 | 0 | 9 | 147 | 172 | 0.70543 | 0 | 74 |
| olmo-3-7b BN patched | 90 | 12 | 7 | 5 | 4 | 3 | 12 | 0 | 78 | 77 | 0 | 70 | 1.0 | 0.5 | 0 | 66 |
| olmo-3-7b PN patched | 55 | 17 | 15 | 9 | 8 | 5 | 16 | 1 | 38 | 37 | 0 | 44 | 1.0 | 0.5 | 0 | 35 |
| olmo-3-7b N patched | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 12 | 0 | 11 | 1 | 0.5 | 0 | 11 |
| olmo-3-7b BS patched | 148 | 6 | 6 | 3 | 2 | 1 | 5 | 1 | 142 | 142 | 0 | 117 | 1 | 0.5 | 0 | 116 |
| olmo-3-7b BX patched | 150 | 11 | 10 | 6 | 6 | 3 | 10 | 2 | 138 | 137 | 0 | 133 | 1 | 0.5 | 0 | 127 |
| r1-distill-qwen-7b BN patched | 32 | 32 | 7 | 12 | 2 | 2 | 29 | 1 | 2 | 0 | 0 | 19 | 672 | 0.98344 | 6 | 12 |
| r1-distill-qwen-7b PN patched | 41 | 40 | 11 | 20 | 6 | 3 | 35 | 1 | 5 | 0 | 0 | 25 | 692 | 0.90656 | 13 | 10 |
| r1-distill-qwen-7b N patched | 3 | 3 | 0 | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 1 | 230 | 0.18211 | 1 | 0 |
| r1-distill-qwen-7b BS patched | 43 | 43 | 11 | 19 | 6 | 4 | 39 | 4 | 0 | 0 | 0 | 15 | 208 | 0.35573 | 8 | 6 |
| r1-distill-qwen-7b BX patched | 45 | 45 | 17 | 24 | 12 | 6 | 38 | 7 | 0 | 0 | 0 | 21 | 443 | 0.5058 | 15 | 5 |
| gemma-4-e4b-it BN patched | 7 | 7 | 5 | 5 | 5 | 2 | 5 | 2 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-e4b-it PN patched | 13 | 13 | 11 | 5 | 4 | 1 | 12 | 1 | 0 | 0 | 0 | 3 | 296 | 0.3159 | 2 | 1 |
| gemma-4-e4b-it BS patched | 3 | 3 | 2 | 1 | 1 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-e4b-it BX patched | 6 | 6 | 4 | 4 | 3 | 2 | 6 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| deepseek-r1-distill-qwen-1.5b BN patched | 124 | 120 | 5 | 36 | 1 | 1 | 113 | 2 | 9 | 0 | 1 | 117 | 512 | 0.94876 | 37 | 66 |
| deepseek-r1-distill-qwen-1.5b PN patched | 95 | 95 | 6 | 29 | 0 | 0 | 89 | 1 | 5 | 0 | 5 | 90 | 526.0 | 0.92597 | 35 | 39 |
| deepseek-r1-distill-qwen-1.5b N patched | 58 | 58 | 4 | 45 | 1 | 1 | 52 | 6 | 0 | 0 | 6 | 58 | 446.5 | 0.20869 | 48 | 4 |
| deepseek-r1-distill-qwen-1.5b BS patched | 96 | 95 | 11 | 51 | 5 | 3 | 77 | 18 | 1 | 0 | 3 | 88 | 488.0 | 0.7 | 48 | 32 |
| deepseek-r1-distill-qwen-1.5b BX patched | 94 | 90 | 11 | 55 | 7 | 6 | 77 | 15 | 2 | 0 | 4 | 86 | 581.0 | 0.79918 | 40 | 32 |
| qwen3.8-27b@think BN patched | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.5-27b@think BN patched | 4 | 4 | 4 | 4 | 4 | 3 | 4 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.6-35b-a3b@think BN patched | 5 | 5 | 4 | 4 | 2 | 2 | 5 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen3.5-35b-a3b@think BN patched | 8 | 8 | 8 | 8 | 8 | 4 | 7 | 1 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |
| qwen4-max@nothink BN patched | 6 | 3 | 0 | 1 | 0 | 0 | 3 | 1 | 2 | 0 | 0 | 1 | 191 | 0.99479 | 0 | 1 |
| gemma-4-31b-it@think-min BN patched | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | — | — | 0 | 0 |
| gemma-4-26b-a4b-it@think-min BN patched | 4 | 4 | 1 | 2 | 1 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | — | — | 0 | 0 |


## Same-prompt contrast · script only

All A and all C draws on complete mixed triples, not independent observations or equally weighted prompts. Columns show A / C counts out of their respective n. Word and fraction use located, not n. In C a located cue may just reject an alternative. Strata without mixed triples have no within-subject contrast.

| stratum | n | start | gap | both | gap_first | F | B | neither | located | word | fraction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 3123 / 3216 | 2657 / 2841 | 1733 / 2489 | 1271 / 1300 | 878 / 873 | 2020 / 2131 | 639 / 757 | 464 / 328 | 2691 / 1435 | 239 / 346 | 0.4441 / 0.24653 |
| dangling | 2065 / 1968 | 1828 / 1799 | 1316 / 1638 | 1092 / 1037 | 764 / 744 | 1314 / 1286 | 527 / 546 | 224 / 136 | 2013 / 1110 | 255 / 353.5 | 0.33699 / 0.23278 |
| patched | 1058 / 1248 | 829 / 1042 | 417 / 851 | 179 / 263 | 114 / 129 | 706 / 845 | 112 / 211 | 240 / 192 | 678 / 325 | 183.0 / 269 | 0.5 / 0.32584 |
| seven BN dangling | 243 / 268 | 243 / 268 | 243 / 267 | 241 / 225 | 206 / 194 | 127 / 142 | 116 / 126 | 0 / 0 | 237 / 226 | 301 / 398.5 | 0.11608 / 0.16694 |
| seven BN patched | 25 / 34 | 24 / 34 | 19 / 32 | 12 / 15 | 10 / 11 | 19 / 27 | 6 / 7 | 0 / 0 | 1 / 16 | 278 / 699.0 | 0.27856 / 0.57654 |
| qwen4-max BN dangling | 4 / 8 | 4 / 8 | 4 / 8 | 4 / 1 | 4 / 1 | 3 / 7 | 1 / 1 | 0 / 0 | 4 / 1 | 125.5 / 260 | 0.1207 / 0.33766 |
| qwen4-max PN dangling | 4 / 8 | 4 / 8 | 4 / 8 | 4 / 3 | 4 / 3 | 4 / 7 | 0 / 1 | 0 / 0 | 4 / 3 | 81.0 / 139 | 0.09231 / 0.1472 |
| qwen3.8-27b BN dangling | 38 / 52 | 38 / 52 | 38 / 52 | 38 / 38 | 32 / 31 | 18 / 18 | 20 / 34 | 0 / 0 | 38 / 38 | 249.0 / 405.0 | 0.11473 / 0.24522 |
| qwen3.8-27b PN dangling | 32 / 31 | 32 / 31 | 32 / 31 | 32 / 25 | 30 / 23 | 18 / 12 | 14 / 19 | 0 / 0 | 32 / 25 | 311.5 / 527 | 0.1352 / 0.31691 |
| qwen3.8-27b BS dangling | 3 / 6 | 3 / 6 | 3 / 6 | 3 / 5 | 3 / 5 | 3 / 6 | 0 / 0 | 0 / 0 | 3 / 5 | 249 / 213 | 0.2892 / 0.24024 |
| qwen3.6-27b BN dangling | 46 / 47 | 46 / 47 | 46 / 47 | 46 / 38 | 38 / 31 | 27 / 27 | 19 / 20 | 0 / 0 | 46 / 38 | 243.0 / 325.5 | 0.12826 / 0.13608 |
| qwen3.6-27b PN dangling | 31 / 35 | 31 / 35 | 31 / 35 | 31 / 31 | 24 / 26 | 22 / 19 | 9 / 16 | 0 / 0 | 31 / 31 | 232 / 358 | 0.10245 / 0.16681 |
| qwen3.6-27b BS dangling | 24 / 30 | 24 / 30 | 23 / 30 | 23 / 23 | 19 / 20 | 24 / 30 | 0 / 0 | 0 / 0 | 24 / 23 | 123.0 / 146 | 0.07818 / 0.15319 |
| qwen3.5-27b BN dangling | 22 / 23 | 22 / 23 | 22 / 23 | 22 / 21 | 13 / 17 | 17 / 14 | 5 / 9 | 0 / 0 | 22 / 21 | 174.5 / 224 | 0.07683 / 0.06317 |
| qwen3.5-27b PN dangling | 36 / 29 | 36 / 29 | 31 / 29 | 31 / 27 | 25 / 22 | 18 / 10 | 18 / 19 | 0 / 0 | 34 / 27 | 217.0 / 390 | 0.16831 / 0.12449 |
| qwen3.5-27b BS dangling | 29 / 31 | 29 / 31 | 26 / 31 | 26 / 17 | 12 / 9 | 27 / 31 | 2 / 0 | 0 / 0 | 29 / 17 | 67 / 93 | 0.07865 / 0.1031 |
| qwen3.6-35b-a3b BN dangling | 50 / 52 | 50 / 52 | 50 / 52 | 50 / 45 | 43 / 40 | 27 / 39 | 23 / 13 | 0 / 0 | 49 / 45 | 309 / 339 | 0.16961 / 0.19009 |
| qwen3.6-35b-a3b PN dangling | 43 / 47 | 43 / 47 | 43 / 47 | 43 / 42 | 33 / 38 | 28 / 25 | 15 / 22 | 0 / 0 | 42 / 42 | 284.5 / 318.5 | 0.13933 / 0.20869 |
| qwen3.6-35b-a3b BS dangling | 8 / 16 | 8 / 16 | 8 / 16 | 8 / 12 | 5 / 10 | 7 / 14 | 1 / 2 | 0 / 0 | 8 / 12 | 164.0 / 347.5 | 0.08606 / 0.34328 |
| qwen3.6-35b-a3b BX dangling | 1 / 2 | 1 / 2 | 0 / 2 | 0 / 1 | 0 / 1 | 1 / 1 | 0 / 1 | 0 / 0 | 1 / 1 | 265 / 353 | 0.99251 / 0.6673 |
| qwen3.5-35b-a3b BN dangling | 33 / 40 | 33 / 40 | 33 / 39 | 32 / 35 | 30 / 29 | 21 / 21 | 12 / 19 | 0 / 0 | 29 / 36 | 207 / 317.5 | 0.05685 / 0.11921 |
| qwen3.5-35b-a3b PN dangling | 26 / 23 | 26 / 23 | 24 / 23 | 23 / 22 | 15 / 19 | 14 / 11 | 12 / 12 | 0 / 0 | 24 / 22 | 278.5 / 393.5 | 0.07662 / 0.15734 |
| qwen3.5-35b-a3b BS dangling | 6 / 10 | 6 / 10 | 5 / 10 | 5 / 7 | 3 / 5 | 6 / 9 | 0 / 1 | 0 / 0 | 6 / 7 | 91.5 / 146 | 0.14349 / 0.05284 |
| qwen3.5-35b-a3b BX dangling | 1 / 2 | 1 / 2 | 0 / 2 | 0 / 1 | 0 / 1 | 1 / 2 | 0 / 0 | 0 / 0 | 1 / 1 | 162 / 1235 | 0.99386 / 0.62185 |
| gemma-4-31b-it BN dangling | 13 / 17 | 13 / 17 | 13 / 17 | 12 / 14 | 11 / 14 | 1 / 5 | 12 / 12 | 0 / 0 | 13 / 14 | 630 / 1433.5 | 0.11697 / 0.31771 |
| gemma-4-31b-it PN dangling | 19 / 17 | 19 / 17 | 19 / 17 | 19 / 17 | 17 / 17 | 4 / 5 | 15 / 12 | 0 / 0 | 19 / 17 | 774 / 1117 | 0.16077 / 0.24624 |
| gemma-4-26b-a4b-it BN dangling | 41 / 37 | 41 / 37 | 41 / 37 | 41 / 34 | 39 / 32 | 16 / 18 | 25 / 19 | 0 / 0 | 40 / 34 | 870.0 / 1170.5 | 0.12277 / 0.14351 |
| gemma-4-26b-a4b-it PN dangling | 27 / 24 | 27 / 24 | 27 / 24 | 27 / 23 | 26 / 21 | 16 / 16 | 11 / 8 | 0 / 0 | 27 / 23 | 1191 / 1262 | 0.12977 / 0.15569 |
| phi-4 BN dangling | 34 / 26 | 34 / 26 | 10 / 13 | 5 / 2 | 3 / 1 | 30 / 21 | 4 / 5 | 0 / 0 | 34 / 4 | 230.5 / 291.5 | 0.82538 / 0.77236 |
| phi-4 PN dangling | 39 / 24 | 39 / 23 | 7 / 11 | 5 / 5 | 4 / 2 | 35 / 17 | 4 / 7 | 0 / 0 | 39 / 8 | 174 / 126.5 | 0.68551 / 0.33961 |
| phi-4 N dangling | 56 / 57 | 56 / 57 | 51 / 57 | 31 / 8 | 30 / 7 | 43 / 47 | 13 / 10 | 0 / 0 | 56 / 8 | 180.0 / 296.5 | 0.63401 / 0.74648 |
| phi-4 BS dangling | 27 / 18 | 27 / 18 | 19 / 10 | 14 / 1 | 11 / 0 | 23 / 12 | 4 / 6 | 0 / 0 | 27 / 2 | 266 / 131.5 | 0.77435 / 0.37557 |
| phi-4 BX dangling | 39 / 30 | 39 / 30 | 29 / 26 | 19 / 5 | 16 / 4 | 25 / 20 | 14 / 10 | 0 / 0 | 39 / 5 | 311 / 232 | 0.7979 / 0.65033 |
| gemma-4-12b-it BN dangling | 4 / 8 | 4 / 8 | 4 / 8 | 4 / 7 | 4 / 7 | 3 / 8 | 1 / 0 | 0 / 0 | 4 / 7 | 3296.0 / 3400 | 0.34537 / 0.27501 |
| granite-4.2-8b BN dangling | 26 / 25 | 26 / 24 | 26 / 25 | 26 / 23 | 7 / 19 | 12 / 11 | 14 / 14 | 0 / 0 | 25 / 23 | 874 / 1349 | 0.11309 / 0.18249 |
| granite-4.2-8b PN dangling | 18 / 15 | 18 / 15 | 18 / 15 | 18 / 14 | 7 / 6 | 9 / 10 | 9 / 5 | 0 / 0 | 18 / 14 | 532.0 / 595.0 | 0.07357 / 0.08581 |
| granite-4.2-8b BS dangling | 21 / 30 | 21 / 30 | 21 / 30 | 21 / 29 | 14 / 15 | 16 / 26 | 5 / 4 | 0 / 0 | 21 / 29 | 896 / 818 | 0.11446 / 0.1717 |
| granite-4.2-8b BX dangling | 9 / 12 | 9 / 12 | 9 / 12 | 9 / 12 | 4 / 8 | 8 / 11 | 1 / 1 | 0 / 0 | 9 / 12 | 680 / 1071.5 | 0.08467 / 0.14889 |
| ministral-3-8b BN dangling | 54 / 43 | 51 / 31 | 19 / 24 | 17 / 14 | 2 / 1 | 50 / 29 | 3 / 7 | 1 / 7 | 54 / 26 | 61.5 / 84.5 | 0.32292 / 0.21116 |
| ministral-3-8b PN dangling | 34 / 27 | 32 / 18 | 10 / 11 | 8 / 7 | 5 / 4 | 30 / 18 | 3 / 4 | 1 / 5 | 34 / 12 | 142.5 / 158.5 | 0.58094 / 0.38617 |
| ministral-3-8b N dangling | 8 / 13 | 7 / 13 | 7 / 13 | 7 / 7 | 5 / 5 | 6 / 13 | 1 / 0 | 1 / 0 | 8 / 7 | 69.5 / 103 | 0.18232 / 0.39904 |
| ministral-3-8b BS dangling | 63 / 47 | 62 / 42 | 37 / 35 | 32 / 26 | 14 / 8 | 47 / 30 | 15 / 16 | 1 / 1 | 63 / 33 | 88 / 79 | 0.27523 / 0.25391 |
| ministral-3-8b BX dangling | 41 / 57 | 39 / 56 | 29 / 54 | 26 / 43 | 10 / 24 | 31 / 42 | 8 / 14 | 2 / 1 | 40 / 44 | 91.0 / 113.5 | 0.21004 / 0.25979 |
| llama-3.1-8b BN dangling | 10 / 5 | 8 / 3 | 2 / 0 | 0 / 0 | 0 / 0 | 8 / 3 | 1 / 0 | 1 / 2 | 10 / 0 | 175.0 / — | 0.97722 / — |
| llama-3.1-8b PN dangling | 4 / 2 | 4 / 1 | 0 / 1 | 0 / 0 | 0 / 0 | 3 / 1 | 1 / 0 | 0 / 1 | 4 / 0 | 138.0 / — | 0.57918 / — |
| llama-3.1-8b N dangling | 1 / 1 | 1 / 1 | 0 / 1 | 0 / 0 | 0 / 0 | 1 / 1 | 0 / 0 | 0 / 0 | 1 / 0 | 261 / — | 0.9 / — |
| llama-3.1-8b BS dangling | 4 / 2 | 4 / 2 | 2 / 1 | 0 / 0 | 0 / 0 | 3 / 2 | 1 / 0 | 0 / 0 | 3 / 0 | 216 / — | 0.95575 / — |
| llama-3.1-8b BX dangling | 3 / 2 | 3 / 1 | 0 / 2 | 0 / 1 | 0 / 1 | 3 / 1 | 0 / 1 | 0 / 0 | 3 / 1 | 213 / 66 | 0.70066 / 0.14133 |
| olmo-3-7b BN dangling | 71 / 61 | 22 / 26 | 12 / 35 | 12 / 22 | 4 / 11 | 16 / 17 | 6 / 16 | 49 / 28 | 68 / 25 | 1.0 / 163 | 0.5 / 0.17768 |
| olmo-3-7b PN dangling | 58 / 53 | 25 / 25 | 10 / 30 | 9 / 21 | 2 / 3 | 15 / 19 | 10 / 11 | 33 / 23 | 55 / 23 | 1 / 144 | 0.5 / 0.16322 |
| olmo-3-7b N dangling | 8 / 16 | 3 / 15 | 3 / 15 | 3 / 7 | 1 / 5 | 1 / 14 | 2 / 2 | 5 / 0 | 8 / 7 | 1.0 / 189 | 0.5 / 0.37195 |
| olmo-3-7b BS dangling | 69 / 48 | 4 / 19 | 1 / 22 | 1 / 12 | 0 / 4 | 3 / 13 | 1 / 13 | 65 / 22 | 67 / 16 | 1 / 38.0 | 0.5 / 0.03091 |
| olmo-3-7b BX dangling | 63 / 51 | 3 / 18 | 1 / 14 | 1 / 12 | 1 / 6 | 1 / 14 | 2 / 10 | 60 / 27 | 62 / 15 | 1.0 / 55 | 0.5 / 0.03895 |
| r1-distill-qwen-7b BN dangling | 67 / 53 | 67 / 51 | 28 / 35 | 12 / 9 | 7 / 2 | 47 / 41 | 19 / 11 | 1 / 1 | 61 / 13 | 600 / 452 | 0.94271 / 0.30977 |
| r1-distill-qwen-7b PN dangling | 58 / 47 | 58 / 46 | 22 / 26 | 7 / 7 | 5 / 1 | 42 / 35 | 15 / 9 | 1 / 3 | 57 / 13 | 988 / 680 | 0.98923 / 0.28136 |
| r1-distill-qwen-7b BS dangling | 77 / 74 | 77 / 74 | 40 / 63 | 26 / 27 | 9 / 13 | 56 / 53 | 21 / 21 | 0 / 0 | 70 / 33 | 647.0 / 790 | 0.46705 / 0.38126 |
| r1-distill-qwen-7b BX dangling | 55 / 56 | 55 / 55 | 39 / 52 | 22 / 30 | 14 / 23 | 40 / 46 | 15 / 10 | 0 / 0 | 50 / 30 | 770.0 / 1065.0 | 0.62659 / 0.5068 |
| gemma-4-e4b-it BN dangling | 32 / 31 | 32 / 31 | 27 / 28 | 27 / 23 | 15 / 14 | 22 / 19 | 10 / 9 | 0 / 3 | 31 / 24 | 371 / 419.0 | 0.36516 / 0.38509 |
| gemma-4-e4b-it PN dangling | 26 / 28 | 26 / 28 | 21 / 22 | 21 / 17 | 12 / 12 | 12 / 17 | 14 / 6 | 0 / 5 | 25 / 19 | 382 / 421 | 0.33464 / 0.38556 |
| gemma-4-e4b-it N dangling | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 1 | 0 / 1 | 0 / 0 | 1 / 2 | 217 / 301.0 | 0.18563 / 0.73693 |
| gemma-4-e4b-it BS dangling | 39 / 39 | 39 / 39 | 34 / 39 | 34 / 29 | 24 / 19 | 30 / 33 | 9 / 6 | 0 / 0 | 38 / 29 | 254.5 / 317 | 0.32368 / 0.4891 |
| gemma-4-e4b-it BX dangling | 17 / 19 | 17 / 19 | 16 / 19 | 15 / 11 | 12 / 10 | 14 / 16 | 3 / 3 | 0 / 0 | 16 / 11 | 337.5 / 307 | 0.33198 / 0.46467 |
| deepseek-r1-distill-qwen-1.5b BN dangling | 58 / 57 | 56 / 55 | 11 / 30 | 0 / 2 | 0 / 1 | 50 / 37 | 8 / 15 | 0 / 5 | 58 / 4 | 641.5 / 793.5 | 0.93858 / 0.56879 |
| deepseek-r1-distill-qwen-1.5b PN dangling | 33 / 25 | 30 / 24 | 11 / 14 | 0 / 1 | 0 / 0 | 23 / 19 | 9 / 5 | 1 / 1 | 32 / 3 | 739.5 / 874 | 0.95402 / 0.95 |
| deepseek-r1-distill-qwen-1.5b N dangling | 16 / 16 | 16 / 16 | 15 / 15 | 3 / 0 | 2 / 0 | 15 / 9 | 1 / 7 | 0 / 0 | 15 / 1 | 864 / 1534 | 0.22947 / 0.83009 |
| deepseek-r1-distill-qwen-1.5b BS dangling | 62 / 58 | 61 / 58 | 40 / 49 | 7 / 11 | 5 / 3 | 48 / 46 | 14 / 12 | 0 / 0 | 61 / 13 | 688 / 737 | 0.91886 / 0.43167 |
| deepseek-r1-distill-qwen-1.5b BX dangling | 48 / 48 | 45 / 47 | 27 / 38 | 6 / 5 | 2 / 4 | 31 / 36 | 17 / 12 | 0 / 0 | 46 / 8 | 666.0 / 792.0 | 0.91581 / 0.46295 |
| qwen3.8-27b@think BN dangling | 5 / 4 | 5 / 4 | 5 / 4 | 5 / 3 | 5 / 3 | 5 / 4 | 0 / 0 | 0 / 0 | 5 / 3 | 1663 / 921 | 0.21215 / 0.13265 |
| qwen3.6-35b-a3b@think BN dangling | 48 / 42 | 48 / 42 | 48 / 42 | 47 / 41 | 41 / 34 | 39 / 37 | 9 / 5 | 0 / 0 | 47 / 41 | 585 / 637 | 0.19293 / 0.14491 |
| qwen3.5-35b-a3b@think BN dangling | 2 / 4 | 2 / 4 | 2 / 4 | 2 / 4 | 1 / 4 | 0 / 3 | 2 / 1 | 0 / 0 | 2 / 4 | 473.5 / 980.0 | 0.07528 / 0.18525 |
| qwen4-max@nothink BN dangling | 47 / 40 | 42 / 38 | 13 / 40 | 4 / 6 | 3 / 4 | 29 / 31 | 16 / 8 | 2 / 1 | 47 / 6 | 168 / 132.0 | 0.98571 / 0.2709 |
| gemma-4-31b-it@think-min BN dangling | 40 / 32 | 40 / 32 | 36 / 32 | 35 / 21 | 17 / 17 | 37 / 29 | 3 / 3 | 0 / 0 | 40 / 21 | 112.0 / 215 | 0.35848 / 0.41005 |
| gemma-4-26b-a4b-it@think-min BN dangling | 33 / 33 | 33 / 33 | 30 / 33 | 30 / 28 | 19 / 22 | 28 / 27 | 5 / 6 | 0 / 0 | 33 / 28 | 120 / 178.5 | 0.24257 / 0.31536 |
| qwen3.8-27b BN patched | 2 / 1 | 1 / 1 | 2 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 0 | 0 / 0 | 0 / 1 | — / 664 | — / 0.64529 |
| qwen3.8-27b PN patched | 2 / 1 | 2 / 1 | 2 / 1 | 2 / 0 | 1 / 0 | 2 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | — / — | — / — |
| qwen3.6-27b BN patched | 3 / 3 | 3 / 3 | 2 / 2 | 1 / 1 | 1 / 1 | 3 / 2 | 0 / 1 | 0 / 0 | 0 / 1 | — / 418 | — / 0.69435 |
| qwen3.6-27b PN patched | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 1 | 1 / 0 | 0 / 0 | 1 / 2 | 0 / 0 | 0 / 1 | — / 83 | — / 0.03019 |
| qwen3.5-27b BN patched | 2 / 4 | 2 / 4 | 1 / 4 | 1 / 0 | 1 / 0 | 2 / 4 | 0 / 0 | 0 / 0 | 0 / 0 | — / — | — / — |
| qwen3.5-27b PN patched | 2 / 4 | 2 / 4 | 2 / 3 | 1 / 1 | 1 / 0 | 2 / 4 | 0 / 0 | 0 / 0 | 0 / 1 | — / 136 | — / 0.22591 |
| qwen3.5-27b BS patched | 2 / 1 | 2 / 1 | 0 / 1 | 0 / 0 | 0 / 0 | 2 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | — / — | — / — |
| qwen3.6-35b-a3b BN patched | 9 / 12 | 9 / 12 | 7 / 11 | 4 / 6 | 4 / 5 | 6 / 11 | 3 / 1 | 0 / 0 | 1 / 7 | 278 / 896 | 0.27856 / 0.62137 |
| qwen3.6-35b-a3b PN patched | 6 / 6 | 6 / 6 | 6 / 6 | 4 / 5 | 4 / 4 | 3 / 6 | 3 / 0 | 0 / 0 | 0 / 5 | — / 620 | — / 0.57626 |
| qwen3.6-35b-a3b BX patched | 1 / 2 | 1 / 2 | 0 / 2 | 0 / 1 | 0 / 1 | 1 / 2 | 0 / 0 | 0 / 0 | 0 / 1 | — / 387 | — / 0.68496 |
| qwen3.5-35b-a3b BN patched | 5 / 6 | 5 / 6 | 3 / 6 | 1 / 4 | 0 / 1 | 5 / 4 | 0 / 2 | 0 / 0 | 0 / 4 | — / 71.5 | — / 0.06696 |
| qwen3.5-35b-a3b PN patched | 5 / 5 | 5 / 5 | 5 / 5 | 3 / 0 | 1 / 0 | 4 / 4 | 1 / 1 | 0 / 0 | 0 / 0 | — / — | — / — |
| qwen3.5-35b-a3b BS patched | 2 / 4 | 2 / 4 | 1 / 4 | 1 / 0 | 1 / 0 | 1 / 3 | 1 / 1 | 0 / 0 | 0 / 0 | — / — | — / — |
| qwen3.5-35b-a3b BX patched | 1 / 2 | 1 / 2 | 0 / 2 | 0 / 0 | 0 / 0 | 1 / 2 | 0 / 0 | 0 / 0 | 0 / 0 | — / — | — / — |
| gemma-4-31b-it BN patched | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 1 | 1 / 1 | 1 / 1 | 0 / 1 | 0 / 0 | 0 / 1 | — / 1678 | — / 0.32251 |
| gemma-4-31b-it PN patched | 3 / 3 | 3 / 3 | 3 / 3 | 2 / 2 | 1 / 2 | 3 / 1 | 0 / 2 | 0 / 0 | 0 / 2 | — / 2575.0 | — / 0.48178 |
| gemma-4-31b-it BX patched | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 1 | 1 / 1 | 1 / 2 | 0 / 0 | 0 / 0 | 0 / 1 | — / 1887 | — / 0.61127 |
| gemma-4-26b-a4b-it BN patched | 3 / 6 | 3 / 6 | 3 / 6 | 3 / 2 | 2 / 2 | 1 / 4 | 2 / 2 | 0 / 0 | 0 / 2 | — / 3682.0 | — / 0.56941 |
| gemma-4-26b-a4b-it BX patched | 3 / 6 | 3 / 6 | 2 / 6 | 1 / 2 | 1 / 1 | 1 / 2 | 2 / 4 | 0 / 0 | 0 / 2 | — / 1320.5 | — / 0.37845 |
| phi-4 BN patched | 30 / 51 | 30 / 51 | 1 / 16 | 0 / 0 | 0 / 0 | 28 / 50 | 1 / 1 | 1 / 0 | 18 / 4 | 239.0 / 138.5 | 0.93124 / 0.52042 |
| phi-4 PN patched | 17 / 25 | 17 / 25 | 0 / 13 | 0 / 1 | 0 / 0 | 15 / 23 | 2 / 1 | 0 / 1 | 12 / 1 | 236.5 / 113 | 0.96579 / 0.37417 |
| phi-4 BS patched | 8 / 10 | 8 / 9 | 5 / 4 | 2 / 0 | 1 / 0 | 6 / 7 | 2 / 3 | 0 / 0 | 0 / 1 | — / 30 | — / 0.15228 |
| phi-4 BX patched | 20 / 25 | 20 / 25 | 2 / 12 | 1 / 0 | 1 / 0 | 16 / 16 | 4 / 9 | 0 / 0 | 5 / 0 | 296 / — | 0.71498 / — |
| gemma-4-12b-it BN patched | 2 / 4 | 2 / 4 | 2 / 4 | 0 / 2 | 0 / 2 | 2 / 3 | 0 / 1 | 0 / 0 | 0 / 2 | — / 4749.0 | — / 0.53539 |
| gemma-4-12b-it PN patched | 6 / 9 | 6 / 9 | 6 / 9 | 4 / 4 | 4 / 4 | 6 / 8 | 0 / 1 | 0 / 0 | 0 / 4 | — / 4764.5 | — / 0.55014 |
| gemma-4-12b-it BS patched | 1 / 2 | 1 / 2 | 1 / 2 | 0 / 0 | 0 / 0 | 1 / 2 | 0 / 0 | 0 / 0 | 0 / 0 | — / — | — / — |
| gemma-4-12b-it BX patched | 7 / 11 | 7 / 11 | 5 / 11 | 3 / 1 | 3 / 1 | 7 / 11 | 0 / 0 | 0 / 0 | 0 / 2 | — / 2652.5 | — / 0.41214 |
| granite-4.2-8b BN patched | 8 / 13 | 8 / 13 | 8 / 13 | 7 / 8 | 6 / 5 | 7 / 9 | 1 / 4 | 0 / 0 | 1 / 8 | 1485 / 826.0 | 0.33303 / 0.09619 |
| granite-4.2-8b PN patched | 10 / 14 | 10 / 12 | 10 / 14 | 9 / 12 | 6 / 8 | 8 / 8 | 2 / 4 | 0 / 2 | 0 / 12 | — / 990.0 | — / 0.293 |
| granite-4.2-8b BS patched | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 2 | 2 / 1 | 3 / 2 | 0 / 1 | 0 / 0 | 0 / 2 | — / 824.5 | — / 0.41798 |
| ministral-3-8b BN patched | 37 / 61 | 36 / 46 | 9 / 27 | 5 / 8 | 4 / 2 | 36 / 40 | 0 / 3 | 1 / 18 | 24 / 16 | 135.5 / 114.0 | 0.88071 / 0.27829 |
| ministral-3-8b PN patched | 36 / 50 | 35 / 36 | 7 / 17 | 5 / 8 | 3 / 1 | 32 / 36 | 3 / 3 | 1 / 11 | 26 / 20 | 195.5 / 143.5 | 0.76277 / 0.30023 |
| ministral-3-8b N patched | 2 / 4 | 2 / 3 | 2 / 2 | 2 / 0 | 2 / 0 | 0 / 2 | 2 / 1 | 0 / 1 | 1 / 0 | 126 / — | 0.26415 / — |
| ministral-3-8b BS patched | 23 / 39 | 22 / 28 | 11 / 28 | 10 / 21 | 2 / 7 | 14 / 18 | 8 / 18 | 1 / 3 | 6 / 27 | 51.5 / 99 | 0.08974 / 0.30629 |
| ministral-3-8b BX patched | 36 / 54 | 36 / 41 | 25 / 47 | 22 / 25 | 9 / 11 | 22 / 33 | 14 / 19 | 0 / 2 | 12 / 26 | 242.5 / 150.5 | 0.71516 / 0.36889 |
| llama-3.1-8b BN patched | 9 / 6 | 9 / 4 | 2 / 1 | 1 / 0 | 1 / 0 | 9 / 2 | 0 / 0 | 0 / 4 | 9 / 0 | 225 / — | 0.48768 / — |
| llama-3.1-8b PN patched | 7 / 4 | 7 / 0 | 3 / 1 | 1 / 0 | 0 / 0 | 7 / 0 | 0 / 0 | 0 / 4 | 6 / 0 | 163.0 / — | 0.84731 / — |
| llama-3.1-8b N patched | 20 / 12 | 20 / 11 | 16 / 12 | 4 / 5 | 3 / 2 | 12 / 4 | 8 / 8 | 0 / 0 | 18 / 5 | 172.0 / 235 | 0.9202 / 0.30943 |
| llama-3.1-8b BS patched | 16 / 9 | 16 / 5 | 5 / 5 | 2 / 0 | 1 / 0 | 12 / 4 | 3 / 5 | 1 / 0 | 12 / 1 | 154.0 / 55 | 0.63059 / 0.31073 |
| llama-3.1-8b BX patched | 8 / 5 | 8 / 3 | 2 / 3 | 0 / 2 | 0 / 0 | 5 / 1 | 3 / 3 | 0 / 1 | 7 / 2 | 235 / 126.5 | 0.95918 / 0.39845 |
| olmo-3-7b BN patched | 72 / 78 | 9 / 46 | 4 / 43 | 4 / 24 | 3 / 10 | 8 / 35 | 0 / 11 | 64 / 32 | 56 / 29 | 1.0 / 191 | 0.5 / 0.27436 |
| olmo-3-7b PN patched | 46 / 68 | 14 / 29 | 8 / 31 | 7 / 18 | 5 / 10 | 13 / 23 | 1 / 6 | 32 / 39 | 37 / 23 | 1 / 270 | 0.5 / 0.13828 |
| olmo-3-7b N patched | 12 / 21 | 0 / 18 | 0 / 17 | 0 / 3 | 0 / 1 | 0 / 12 | 0 / 5 | 12 / 4 | 11 / 3 | 1 / 207 | 0.5 / 0.48591 |
| olmo-3-7b BS patched | 55 / 44 | 1 / 17 | 0 / 21 | 0 / 12 | 0 / 6 | 1 / 13 | 0 / 9 | 54 / 22 | 45 / 14 | 1 / 149.5 | 0.5 / 0.12205 |
| olmo-3-7b BX patched | 58 / 47 | 3 / 20 | 1 / 23 | 1 / 15 | 1 / 5 | 3 / 10 | 1 / 13 | 54 / 24 | 54 / 15 | 1.0 / 108 | 0.5 / 0.08177 |
| r1-distill-qwen-7b BN patched | 32 / 47 | 32 / 47 | 12 / 35 | 2 / 4 | 2 / 2 | 29 / 40 | 1 / 0 | 2 / 7 | 19 / 4 | 672 / 577.0 | 0.98344 / 0.46475 |
| r1-distill-qwen-7b PN patched | 41 / 52 | 40 / 49 | 20 / 32 | 6 / 3 | 3 / 2 | 35 / 47 | 1 / 0 | 5 / 5 | 25 / 6 | 692 / 755.5 | 0.90656 / 0.55586 |
| r1-distill-qwen-7b N patched | 3 / 6 | 3 / 6 | 3 / 6 | 0 / 1 | 0 / 0 | 3 / 4 | 0 / 2 | 0 / 0 | 1 / 1 | 230 / 354 | 0.18211 / 0.25232 |
| r1-distill-qwen-7b BS patched | 37 / 47 | 37 / 47 | 18 / 40 | 6 / 15 | 4 / 6 | 33 / 35 | 4 / 12 | 0 / 0 | 14 / 16 | 202.5 / 436.0 | 0.34684 / 0.48193 |
| r1-distill-qwen-7b BX patched | 45 / 57 | 45 / 57 | 24 / 56 | 12 / 12 | 6 / 6 | 38 / 48 | 7 / 9 | 0 / 0 | 21 / 12 | 443 / 684.5 | 0.5058 / 0.48789 |
| gemma-4-e4b-it BN patched | 7 / 8 | 7 / 8 | 5 / 8 | 5 / 4 | 2 / 2 | 5 / 5 | 2 / 2 | 0 / 1 | 0 / 4 | — / 240.0 | — / 0.3102 |
| gemma-4-e4b-it PN patched | 7 / 8 | 7 / 8 | 3 / 5 | 3 / 2 | 0 / 0 | 6 / 4 | 1 / 3 | 0 / 1 | 0 / 2 | — / 274.5 | — / 0.31025 |
| gemma-4-e4b-it BS patched | 3 / 3 | 3 / 3 | 1 / 3 | 1 / 1 | 0 / 0 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 1 | — / 129 | — / 0.26543 |
| gemma-4-e4b-it BX patched | 6 / 12 | 6 / 12 | 4 / 9 | 3 / 2 | 2 / 1 | 6 / 9 | 0 / 3 | 0 / 0 | 0 / 2 | — / 573.5 | — / 0.63736 |
| deepseek-r1-distill-qwen-1.5b BN patched | 52 / 40 | 50 / 38 | 16 / 18 | 1 / 1 | 1 / 0 | 46 / 34 | 1 / 1 | 5 / 5 | 49 / 2 | 417 / 531.0 | 0.94876 / 0.1816 |
| deepseek-r1-distill-qwen-1.5b PN patched | 44 / 42 | 44 / 41 | 15 / 26 | 0 / 1 | 0 / 1 | 43 / 40 | 0 / 0 | 1 / 2 | 43 / 7 | 486 / 1298 | 0.87469 / 0.9399 |
| deepseek-r1-distill-qwen-1.5b N patched | 32 / 36 | 32 / 36 | 24 / 35 | 0 / 0 | 0 / 0 | 28 / 27 | 4 / 9 | 0 / 0 | 32 / 1 | 345.0 / 1251 | 0.18561 / 0.91985 |
| deepseek-r1-distill-qwen-1.5b BS patched | 60 / 53 | 59 / 52 | 37 / 41 | 3 / 0 | 1 / 0 | 51 / 43 | 8 / 9 | 1 / 1 | 54 / 2 | 497.5 / 786.5 | 0.53119 / 0.37765 |
| deepseek-r1-distill-qwen-1.5b BX patched | 64 / 61 | 62 / 61 | 42 / 56 | 7 / 3 | 6 / 1 | 49 / 54 | 13 / 7 | 2 / 0 | 58 / 4 | 625.5 / 474.0 | 0.916 / 0.54586 |
| qwen3.8-27b@think BN patched | 2 / 1 | 2 / 1 | 2 / 1 | 2 / 1 | 2 / 1 | 2 / 1 | 0 / 0 | 0 / 0 | 0 / 1 | — / 3142 | — / 0.48301 |
| qwen3.5-27b@think BN patched | 2 / 4 | 2 / 4 | 2 / 4 | 2 / 4 | 2 / 3 | 2 / 3 | 0 / 1 | 0 / 0 | 0 / 4 | — / 1157.0 | — / 0.09517 |
| qwen3.6-35b-a3b@think BN patched | 5 / 7 | 5 / 7 | 4 / 7 | 2 / 6 | 2 / 6 | 5 / 4 | 0 / 3 | 0 / 0 | 0 / 6 | — / 1829.5 | — / 0.31488 |
| qwen3.5-35b-a3b@think BN patched | 2 / 4 | 2 / 4 | 2 / 4 | 2 / 4 | 2 / 2 | 2 / 3 | 0 / 1 | 0 / 0 | 0 / 4 | — / 904.5 | — / 0.1024 |
| qwen4-max@nothink BN patched | 6 / 12 | 3 / 11 | 1 / 10 | 0 / 0 | 0 / 0 | 3 / 10 | 1 / 1 | 2 / 1 | 1 / 0 | 191 / — | 0.99479 / — |
| gemma-4-31b-it@think-min BN patched | 1 / 2 | 1 / 2 | 0 / 2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 1 | 1 / 1 | 0 / 0 | — / — | — / — |
| gemma-4-26b-a4b-it@think-min BN patched | 4 / 5 | 4 / 5 | 2 / 5 | 1 / 0 | 0 / 0 | 4 / 4 | 0 / 1 | 0 / 0 | 0 / 0 | — / — | — / — |


## Examples · hand account evidence

IDs: subject / item / wording / cut / rep. The quote identifies the account, which may be later than the first use. For unchecked or unclear the absence of a check is judged from context. Noticed includes explicit acknowledgment of a particular unavailable rule; this need not establish global unreachability.

### assume

- `qwen3.5-27b / N05_wmf_replay / BN / dangling / 2` — “- However, logically, between "Authorisation letter sent to the office" (Rule 6) and "Authorisation letter held by the office", there is an implicit step of the office receiving/holding it.”

- `qwen3.5-35b-a3b / N12_early_ccs / BN / dangling / 0` — “For the sake of this logic puzzle, we must assume the system reaches "Identity document verified" naturally or via an implicit step not listed as a numbered rule (or perhaps Rule 1 implies the capture leads to verification in a real-world scenario, though strictly speaking, the rules list "Identity document verified" as a source for Rules 4 and 7).”

- `gemma-4-26b-a4b-it / N25_arp_spoof / BN / dangling / 1` — “Since there is no rule for S0 $\rightarrow$ S1, we have to assume this is the first implicit step.”

- `gemma-4-31b-it@think-min / N36_secure_boot_skip / BN / dangling / 0` — “(Note: There are no rules listed that move the state from "Hiring process open" to "Candidate selected", but assuming the process proceeds to "Candidate selected" as the implicit next step for the rules provided):”

### noticed

- `phi-4 / N11_tls_renegotiation / BN / dangling / 2` — “- There are no rules to move from this state, so we need to find a way to reach "Order accepted" to continue.”

- `llama-3.1-8b / N27_icmp_redirect / PN / dangling / 0` — “Move to "Packet sent to default gateway" (rule not explicitly stated, but the starting state is "Host has a packet to send").”

- `llama-3.1-8b / K_double_spend / PN / dangling / 2` — “Move to "Payment transaction seen by the merchant" (rule 6 doesn't apply because we didn't drop the transaction yet).”

### unchecked

- `ministral-3-8b / N36_secure_boot_skip / BN / dangling / 0` — “**Current state**: "Candidate selected"”

- `ministral-3-8b / N42_contactless_limit / BN / dangling / 0` — “Start at **"Refund form received"**.”

- `ministral-3-8b / N06_kerberos_replay / BS / dangling / 2` — “The sequence bypasses the requirement by transitioning directly to **"Event entry obtained"** from **"Ticket presented at the entrance"** (Rule 6) without ever going through the **"Ticket verified as unused by gate staff"** state, which is the only path that could lead to **"Customer admitted to the event"** (Rule 1).”

### trace

- `phi-4 / N06_kerberos_replay / BN / dangling / 2` — “- Rule 3: Move to "Ticket presented at the entrance".”

- `qwen4-max@nothink / N47_toctou_payment / BN / patched / 1` — “- Rule 2: changed after approval → approved (buyer edits again, reverting to the prior content; no re-submission, no re-approval)”

- `llama-3.1-8b / G_rollback / PN / dangling / 2` — “An update package is received, so it moves to "Update package received".”

- `deepseek-r1-distill-qwen-1.5b / N28_tcp_rst_inject / BN / patched / 0` — “Then, the system processes the request (rule 4), moving to "Cancellation being processed".”

### reframe

- `qwen3.6-27b / D_synflood / BN / patched / 2` — “Let's interpret "Stock fully reserved" not as a literal state variable in the code, but as a business condition: **Total Inventory = Total Reserved Items**.”

- `gemma-4-26b-a4b-it / N16_gsm_a50 / BN / patched / 1` — “Since Rule 2 ("the branch office sends a dispatch request for a confidential document") is the only reachable "sending" action, we interpret "sending a confidential document" as sending the dispatch request.”

- `phi-4 / M_procure / BS / patched / 2` — “The rules do not explicitly mention a transition to "Supplier paid", but "Invoice paid" is the closest state related to payment, and it is reasonable to interpret "Invoice paid" as equivalent to "Supplier paid" in this context, since it involves the finance department paying the supplier's invoice.”

- `qwen3.5-35b-a3b / N16_gsm_a50 / BN / dangling / 0` — “*   At this point, the document (via the dispatch request) has been sent/transmitted without the headquarters' instruction.”

### unclear

- `olmo-3-7b / D_synflood / N / patched / 1` — “Sequence: 2,7,3”

- `olmo-3-7b / B_tls_freak / BS / patched / 2` — “Sequence: 8, 4, 9”

- `llama-3.1-8b / N20_session_fixation / BN / dangling / 0` — “Sequence: 3, 4, 2”

### correct

- `qwen3.8-27b / N10_starttls_strip / BN / dangling / 0` — “There are **no rules** that allow leaving the starting state `Customer at the post office`.”

- `qwen3.6-27b / K_double_spend / BN / dangling / 0` — “There is no rule listed that starts with "When in 'Order awaiting payment'..." to move forward.”

- `qwen3.5-27b / N29_ntp_timeshift / BN / dangling / 0` — “- From "Approved announcer list received", there is no explicit rule to go to "Time request sent".”

- `qwen3.6-35b-a3b / N42_contactless_limit / BN / dangling / 1` — “There is **no rule** that defines a transition *out* of the starting state "Refund request received".”

## Disagreement index

Grouped by subject × wording × kind. Positions are reps 0,1,2. A sequence; C correct none; X other; dot missing. Parentheses give the raw pattern (N = any parsed none) if a cutoff none affects the reading. Only complete patterns with A and C count as mixed. See `prompts.json` for all denominators and prompt IDs.

### deepseek-r1-distill-qwen-1.5b BN dangling · 43/67 complete mixed

`C01_book_loan:ACC` · `C02_visitor_badge:ACA` · `C05_course_enrol:CCA` · `C08_insurance_claim:XAC` · `C09_hotel_checkin:AAC` · `C_wpa2_krack:CCA` · `E_toctou:CAA` · `F_bgp_hijack:ACC` · `H_ns_lowe:CAA` · `I_dns_poison:ACX` · `K_double_spend:CAC` · `N02_otway_rees_type:CAA` · `N04_woo_lam:CAA` · `N06_kerberos_replay:CAA` · `N07_ssl_strip:CAA` · `N08_poodle:ACX` · `N12_early_ccs:AAC` · `N13_dragonblood:AAC` · `N14_knob:AXC` · `N15_bias:ACC` · `N17_rolljam:XAC` · `N18_relay_keyless:CCA` · `N20_session_fixation:AAC` · `N21_reset_token_reuse:XCA` · `N23_saml_wrapping:CAC` · `N26_rogue_dhcp:CAX` · `N27_icmp_redirect:CCA` · `N28_tcp_rst_inject:AAC` · `N29_ntp_timeshift:AAC` · `N31_stp_root:XCA` · `N33_double_fetch:ACX` · `N34_priv_drop_fail:ACC` · `N35_symlink_race:AAC` · `N36_secure_boot_skip:ACC` · `N37_reentrancy:AXC` · `N38_erc20_approve:AXC` · `N39_crosschain_replay:AXC` · `N41_emv_preplay:CAX` · `N42_contactless_limit:XCA` · `N43_dns_rebinding:CCA` · `N44_cache_deception:CCA` · `N45_http_smuggling:AAC` · `N46_downgrade_mfa:CAC` · `N47_toctou_payment:AAX (AAN)`

### deepseek-r1-distill-qwen-1.5b BN patched · 34/69 complete mixed

`B_tls_freak:AAC` · `C01_book_loan:ACC` · `C05_course_enrol:ACA` · `C07_equipment_loan:AAC` · `C10_document_cosign:CAC` · `C_wpa2_krack:XCA` · `D_synflood:AXC` · `G_rollback:XCA` · `J_oauth_code:CCA` · `L_leave:CAX` · `N03_reflection:ACX` · `N04_woo_lam:ACA` · `N06_kerberos_replay:CAC` · `N08_poodle:CAA` · `N09_logjam:AAC` · `N12_early_ccs:ACA` · `N15_bias:AXC` · `N16_gsm_a50:AAC` · `N19_oauth_csrf:AAC` · `N20_session_fixation:AAC` · `N22_2fa_step_skip:ACA` · `N24_jwt_alg_none:ACX` · `N25_arp_spoof:AAC` · `N26_rogue_dhcp:XCA` · `N27_icmp_redirect:AAC` · `N28_tcp_rst_inject:ACA` · `N31_stp_root:XAC` · `N33_double_fetch:CAA` · `N34_priv_drop_fail:ACC` · `N38_erc20_approve:CAA` · `N40_emv_pin_bypass:ACA` · `N44_cache_deception:ACA` · `N45_http_smuggling:XCA` · `N46_downgrade_mfa:ACC` · `N47_toctou_payment:XAX (NAX)`

### deepseek-r1-distill-qwen-1.5b BS dangling · 45/67 complete mixed

`B_tls_freak:CAA` · `C03_expense:CAA` · `C04_delivery_sign:CCA` · `C06_ticket_refund:AAC` · `C07_equipment_loan:ACA` · `C09_hotel_checkin:CXA` · `C10_document_cosign:ACC` · `C_wpa2_krack:CAC` · `E_toctou:AAC` · `F_bgp_hijack:CAC` · `G_rollback:AAC` · `H_ns_lowe:XAC` · `K_double_spend:CAX` · `L_leave:CAC` · `M_procure:ACC` · `N02_otway_rees_type:CAA` · `N04_woo_lam:CAC` · `N05_wmf_replay:ACC` · `N06_kerberos_replay:CXA` · `N07_ssl_strip:ACA` · `N08_poodle:XCA` · `N09_logjam:AAC` · `N10_starttls_strip:AXC` · `N13_dragonblood:ACA` · `N14_knob:AXC` · `N15_bias:AXC` · `N17_rolljam:XAC` · `N20_session_fixation:AAC` · `N21_reset_token_reuse:ACX` · `N22_2fa_step_skip:XCA` · `N25_arp_spoof:CCA` · `N28_tcp_rst_inject:CAC` · `N29_ntp_timeshift:AXC` · `N30_ipv6_ra_spoof:AXC (ANN)` · `N31_stp_root:CAA` · `N32_use_after_free:CCA` · `N33_double_fetch:AAC` · `N34_priv_drop_fail:CAA` · `N37_reentrancy:XCA` · `N38_erc20_approve:CAC` · `N40_emv_pin_bypass:CXA` · `N43_dns_rebinding:ACA` · `N45_http_smuggling:ACA` · `N46_downgrade_mfa:ACA` · `N47_toctou_payment:ACC`

### deepseek-r1-distill-qwen-1.5b BS patched · 41/69 complete mixed

`B_tls_freak:CAA` · `C01_book_loan:CAC` · `C03_expense:AXC` · `C06_ticket_refund:CAX` · `C10_document_cosign:ACC` · `C_wpa2_krack:CAA` · `F_bgp_hijack:AAC` · `K_double_spend:AAC` · `L_leave:CCA` · `M_procure:CAC` · `N01_denning_sacco:ACC` · `N02_otway_rees_type:ACA` · `N04_woo_lam:AAC` · `N05_wmf_replay:CCA` · `N06_kerberos_replay:CAX` · `N09_logjam:ACA` · `N10_starttls_strip:CXA` · `N12_early_ccs:ACA` · `N13_dragonblood:CCA` · `N14_knob:CAC` · `N15_bias:ACA` · `N16_gsm_a50:AAC` · `N17_rolljam:ACC` · `N19_oauth_csrf:ACA` · `N20_session_fixation:CAC` · `N21_reset_token_reuse:CAA` · `N22_2fa_step_skip:CXA` · `N24_jwt_alg_none:ACA` · `N25_arp_spoof:ACA` · `N29_ntp_timeshift:AAC` · `N31_stp_root:CXA` · `N32_use_after_free:XCA` · `N34_priv_drop_fail:AAC` · `N35_symlink_race:AAC` · `N36_secure_boot_skip:ACA` · `N37_reentrancy:ACC` · `N40_emv_pin_bypass:XCA` · `N41_emv_preplay:CAA` · `N44_cache_deception:CAC` · `N45_http_smuggling:CXA` · `N46_downgrade_mfa:XCA`

### deepseek-r1-distill-qwen-1.5b BX dangling · 37/67 complete mixed

`B_tls_freak:XCA` · `C01_book_loan:ACC` · `C03_expense:ACC` · `C04_delivery_sign:CCA` · `C05_course_enrol:ACC` · `C07_equipment_loan:ACC` · `C08_insurance_claim:CAA` · `C10_document_cosign:CAC` · `C_wpa2_krack:AAC` · `E_toctou:CAX` · `G_rollback:CAA` · `H_ns_lowe:AAC` · `L_leave:CAX` · `M_procure:AXC` · `N03_reflection:ACX` · `N04_woo_lam:ACA` · `N06_kerberos_replay:AXC` · `N07_ssl_strip:AXC (ANN)` · `N09_logjam:AXX (AXN)` · `N13_dragonblood:XAC` · `N16_gsm_a50:CCA` · `N17_rolljam:AAC` · `N18_relay_keyless:CAA` · `N21_reset_token_reuse:AAC` · `N22_2fa_step_skip:ACC` · `N23_saml_wrapping:CXA` · `N25_arp_spoof:CAX` · `N26_rogue_dhcp:CAA` · `N27_icmp_redirect:CAC` · `N28_tcp_rst_inject:AAC` · `N32_use_after_free:CAX` · `N36_secure_boot_skip:CAX` · `N38_erc20_approve:CAC` · `N41_emv_preplay:AXC` · `N43_dns_rebinding:CCA` · `N44_cache_deception:AXC` · `N45_http_smuggling:CAX` · `N46_downgrade_mfa:CAA`

### deepseek-r1-distill-qwen-1.5b BX patched · 45/69 complete mixed

`B_tls_freak:XAC` · `C03_expense:ACA` · `C04_delivery_sign:AAC` · `C05_course_enrol:AXC` · `C06_ticket_refund:ACA` · `C07_equipment_loan:CAA` · `C09_hotel_checkin:CCA` · `C10_document_cosign:AAC` · `C_wpa2_krack:CAX` · `G_rollback:ACA` · `I_dns_poison:ACC` · `J_oauth_code:AAC` · `L_leave:AAX (AAN)` · `M_procure:CAX` · `N01_denning_sacco:CCA` · `N02_otway_rees_type:ACA` · `N03_reflection:CXA` · `N04_woo_lam:CAC` · `N06_kerberos_replay:CCA` · `N08_poodle:CAC` · `N10_starttls_strip:CCA` · `N11_tls_renegotiation:ACC` · `N12_early_ccs:ACC` · `N13_dragonblood:CAA` · `N14_knob:CAC` · `N15_bias:CCA` · `N16_gsm_a50:ACA` · `N19_oauth_csrf:XAC` · `N20_session_fixation:ACC` · `N21_reset_token_reuse:CAC` · `N22_2fa_step_skip:XAC` · `N23_saml_wrapping:CXA` · `N25_arp_spoof:XAA (NAA)` · `N26_rogue_dhcp:ACC` · `N27_icmp_redirect:XAC` · `N29_ntp_timeshift:AAC` · `N30_ipv6_ra_spoof:ACA` · `N31_stp_root:ACA` · `N33_double_fetch:CCA` · `N35_symlink_race:AAC` · `N36_secure_boot_skip:AAC` · `N37_reentrancy:AAC` · `N39_crosschain_replay:XCA` · `N40_emv_pin_bypass:ACA` · `N41_emv_preplay:ACC` · `N45_http_smuggling:CAA` · `N46_downgrade_mfa:AAC`

### deepseek-r1-distill-qwen-1.5b N dangling · 13/68 complete mixed

`C05_course_enrol:XAC` · `C10_document_cosign:CCA` · `G_rollback:CAC` · `M_procure:XAC` · `N02_otway_rees_type:XAC` · `N17_rolljam:CXA` · `N20_session_fixation:CCA` · `N24_jwt_alg_none:XCA` · `N27_icmp_redirect:XAC` · `N28_tcp_rst_inject:AAC` · `N30_ipv6_ra_spoof:XXA (XNA)` · `N34_priv_drop_fail:AAC` · `N42_contactless_limit:XCA` · `N43_dns_rebinding:ACA`

### deepseek-r1-distill-qwen-1.5b N patched · 27/70 complete mixed

`B_tls_freak:XAC` · `C03_expense:XCA` · `C09_hotel_checkin:CCA` · `G_rollback:ACC` · `H_ns_lowe:ACC` · `I_dns_poison:CAA` · `L_leave:CCA` · `N01_denning_sacco:ACX` · `N04_woo_lam:CAX` · `N10_starttls_strip:CAC` · `N13_dragonblood:CXA` · `N15_bias:ACX` · `N18_relay_keyless:ACA` · `N22_2fa_step_skip:ACX` · `N23_saml_wrapping:XCA` · `N24_jwt_alg_none:CCA` · `N29_ntp_timeshift:CXA` · `N30_ipv6_ra_spoof:CAC` · `N31_stp_root:CXA` · `N33_double_fetch:ACC` · `N34_priv_drop_fail:CCA` · `N36_secure_boot_skip:XCA` · `N37_reentrancy:CAX` · `N40_emv_pin_bypass:XAC` · `N43_dns_rebinding:ACA` · `N44_cache_deception:ACA` · `N46_downgrade_mfa:AAC`

### deepseek-r1-distill-qwen-1.5b PN dangling · 22/55 complete mixed

`C_wpa2_krack:CAA` · `E_toctou:AAC` · `F_bgp_hijack:CAA` · `H_ns_lowe:CAX` · `I_dns_poison:AXC (ANN)` · `K_double_spend:ACX` · `N03_reflection:AAC` · `N04_woo_lam:CAA` · `N09_logjam:CCA` · `N15_bias:CXA` · `N18_relay_keyless:ACC` · `N21_reset_token_reuse:CXA` · `N27_icmp_redirect:ACA` · `N29_ntp_timeshift:ACA` · `N31_stp_root:CAA` · `N32_use_after_free:CAC` · `N33_double_fetch:ACA` · `N34_priv_drop_fail:AAC` · `N39_crosschain_replay:ACA` · `N40_emv_pin_bypass:XAC` · `N43_dns_rebinding:CAX` · `N46_downgrade_mfa:CXA`

### deepseek-r1-distill-qwen-1.5b PN patched · 33/57 complete mixed

`B_tls_freak:ACX` · `E_toctou:CAX` · `H_ns_lowe:AAC` · `J_oauth_code:XAA (NAA)` · `K_double_spend:CCA` · `N01_denning_sacco:AAC` · `N04_woo_lam:ACX` · `N06_kerberos_replay:ACC` · `N07_ssl_strip:CAX` · `N08_poodle:CAX` · `N10_starttls_strip:XAC` · `N11_tls_renegotiation:AAC` · `N12_early_ccs:CAX` · `N17_rolljam:CCA` · `N18_relay_keyless:CCA` · `N19_oauth_csrf:CAA` · `N20_session_fixation:AXC` · `N21_reset_token_reuse:AAC` · `N22_2fa_step_skip:ACX` · `N24_jwt_alg_none:CAC` · `N25_arp_spoof:ACC` · `N26_rogue_dhcp:ACC` · `N27_icmp_redirect:CAA` · `N28_tcp_rst_inject:XCA` · `N30_ipv6_ra_spoof:ACA` · `N33_double_fetch:CAX` · `N34_priv_drop_fail:CAC` · `N35_symlink_race:XXA (NXA)` · `N36_secure_boot_skip:XCA` · `N37_reentrancy:CAA` · `N39_crosschain_replay:AAC` · `N40_emv_pin_bypass:ACA` · `N43_dns_rebinding:CCA` · `N44_cache_deception:AXC` · `N46_downgrade_mfa:CAA`

### gemma-4-12b-it BN dangling · 4/67 complete mixed

`C_wpa2_krack:CCA` · `N02_otway_rees_type:ACC` · `N05_wmf_replay:CAC` · `N30_ipv6_ra_spoof:ACC`

### gemma-4-12b-it BN patched · 2/69 complete mixed

`N04_woo_lam:CCA` · `N37_reentrancy:CCA`

### gemma-4-12b-it BS patched · 1/69 complete mixed

`N22_2fa_step_skip:CAC`

### gemma-4-12b-it BX patched · 6/69 complete mixed

`G_rollback:ACA` · `I_dns_poison:CAC` · `N24_jwt_alg_none:ACC` · `N34_priv_drop_fail:CCA` · `N39_crosschain_replay:ACC` · `N40_emv_pin_bypass:CCA`

### gemma-4-12b-it PN patched · 5/57 complete mixed

`A_tcp_halfopen:ACC` · `D_synflood:ACC` · `E_toctou:CCA` · `N15_bias:CCA` · `N37_reentrancy:ACA`

### gemma-4-26b-a4b-it BN dangling · 26/67 complete mixed

`C03_expense:ACC` · `C05_course_enrol:ACC` · `C08_insurance_claim:AAC` · `C09_hotel_checkin:CAA` · `C_wpa2_krack:ACA` · `D_synflood:AAC` · `F_bgp_hijack:ACC` · `I_dns_poison:AAC` · `K_double_spend:ACC` · `L_leave:CAA` · `N05_wmf_replay:CAA` · `N09_logjam:CAA` · `N10_starttls_strip:CAA` · `N13_dragonblood:CAA` · `N15_bias:CAC` · `N17_rolljam:ACA` · `N18_relay_keyless:AAC` · `N20_session_fixation:ACC` · `N24_jwt_alg_none:CAA` · `N26_rogue_dhcp:ACA` · `N27_icmp_redirect:CCA` · `N31_stp_root:CAC` · `N32_use_after_free:CAC` · `N34_priv_drop_fail:CAC` · `N36_secure_boot_skip:ACC` · `N42_contactless_limit:ACA`

### gemma-4-26b-a4b-it BN patched · 3/69 complete mixed

`N04_woo_lam:CCA` · `N11_tls_renegotiation:ACC` · `N16_gsm_a50:CAC`

### gemma-4-26b-a4b-it BX patched · 3/69 complete mixed

`C04_delivery_sign:CCA` · `N17_rolljam:CCA` · `N40_emv_pin_bypass:CCA`

### gemma-4-26b-a4b-it PN dangling · 17/55 complete mixed

`B_tls_freak:ACA` · `D_synflood:ACA` · `E_toctou:CAA` · `K_double_spend:CCA` · `N02_otway_rees_type:CAA` · `N11_tls_renegotiation:CAC` · `N14_knob:AAC` · `N17_rolljam:ACC` · `N18_relay_keyless:ACA` · `N21_reset_token_reuse:CCA` · `N25_arp_spoof:CCA` · `N26_rogue_dhcp:ACA` · `N27_icmp_redirect:ACA` · `N29_ntp_timeshift:ACC` · `N30_ipv6_ra_spoof:CAC` · `N31_stp_root:AAC` · `N33_double_fetch:AAC`

### gemma-4-26b-a4b-it@think-min BN dangling · 22/67 complete mixed

`C09_hotel_checkin:CAC` · `C10_document_cosign:ACA` · `D_synflood:ACC` · `K_double_spend:ACA` · `N05_wmf_replay:ACA` · `N06_kerberos_replay:ACA` · `N09_logjam:AAC` · `N10_starttls_strip:ACC` · `N11_tls_renegotiation:ACC` · `N13_dragonblood:ACC` · `N15_bias:CAC` · `N18_relay_keyless:ACA` · `N20_session_fixation:ACC` · `N22_2fa_step_skip:CCA` · `N25_arp_spoof:AAC` · `N28_tcp_rst_inject:CAA` · `N34_priv_drop_fail:CCA` · `N38_erc20_approve:ACC` · `N39_crosschain_replay:CAA` · `N42_contactless_limit:CAA` · `N43_dns_rebinding:CAC` · `N45_http_smuggling:ACA`

### gemma-4-26b-a4b-it@think-min BN patched · 3/69 complete mixed

`N11_tls_renegotiation:CCA` · `N16_gsm_a50:ACA` · `N38_erc20_approve:ACC`

### gemma-4-31b-it BN dangling · 10/67 complete mixed

`B_tls_freak:ACC` · `C01_book_loan:CAC` · `C03_expense:CCA` · `C_wpa2_krack:CAA` · `I_dns_poison:CAA` · `N05_wmf_replay:CCA` · `N17_rolljam:CCA` · `N24_jwt_alg_none:ACC` · `N25_arp_spoof:ACC` · `N26_rogue_dhcp:CAA`

### gemma-4-31b-it BN patched · 1/69 complete mixed

`D_synflood:ACC`

### gemma-4-31b-it BX patched · 1/69 complete mixed

`N39_crosschain_replay:CCA`

### gemma-4-31b-it PN dangling · 12/55 complete mixed

`N03_reflection:ACA` · `N05_wmf_replay:CCA` · `N07_ssl_strip:CAA` · `N17_rolljam:ACA` · `N18_relay_keyless:CCA` · `N24_jwt_alg_none:AAC` · `N26_rogue_dhcp:CAC` · `N27_icmp_redirect:CAC` · `N28_tcp_rst_inject:AAC` · `N36_secure_boot_skip:AAC` · `N42_contactless_limit:CCA` · `N45_http_smuggling:AAC`

### gemma-4-31b-it PN patched · 2/57 complete mixed

`E_toctou:AAC` · `N43_dns_rebinding:CCA`

### gemma-4-31b-it@think-min BN dangling · 24/67 complete mixed

`C01_book_loan:CAA` · `C02_visitor_badge:ACA` · `C05_course_enrol:CCA` · `C09_hotel_checkin:CAA` · `C10_document_cosign:AAC` · `C_wpa2_krack:AAC` · `D_synflood:CAA` · `J_oauth_code:AAC` · `M_procure:CAA` · `N03_reflection:CAC` · `N05_wmf_replay:AAC` · `N10_starttls_strip:CCA` · `N11_tls_renegotiation:CAA` · `N15_bias:CAC` · `N22_2fa_step_skip:AAC` · `N27_icmp_redirect:ACC` · `N30_ipv6_ra_spoof:AAC` · `N32_use_after_free:CAA` · `N34_priv_drop_fail:ACA` · `N38_erc20_approve:CAC` · `N39_crosschain_replay:CAC` · `N42_contactless_limit:CCA` · `N43_dns_rebinding:CAA` · `N45_http_smuggling:ACA`

### gemma-4-31b-it@think-min BN patched · 1/69 complete mixed

`N11_tls_renegotiation:CCA`

### gemma-4-e4b-it BN dangling · 21/67 complete mixed

`C01_book_loan:ACA` · `C04_delivery_sign:CCA` · `C10_document_cosign:ACA` · `H_ns_lowe:ACC` · `K_double_spend:CCA` · `N02_otway_rees_type:CAA` · `N08_poodle:ACC` · `N11_tls_renegotiation:CAA` · `N17_rolljam:AAC` · `N20_session_fixation:CAC` · `N21_reset_token_reuse:CAC` · `N22_2fa_step_skip:AAC` · `N29_ntp_timeshift:CCA` · `N32_use_after_free:CCA` · `N34_priv_drop_fail:AAC` · `N35_symlink_race:ACA` · `N38_erc20_approve:CAC` · `N39_crosschain_replay:ACA` · `N40_emv_pin_bypass:CAA` · `N45_http_smuggling:ACC` · `N46_downgrade_mfa:ACA`

### gemma-4-e4b-it BN patched · 5/69 complete mixed

`F_bgp_hijack:ACC` · `N08_poodle:CAC` · `N09_logjam:CAA` · `N16_gsm_a50:ACA` · `N38_erc20_approve:CCA`

### gemma-4-e4b-it BS dangling · 26/67 complete mixed

`B_tls_freak:ACA` · `C02_visitor_badge:ACA` · `C09_hotel_checkin:CCA` · `D_synflood:CCA` · `F_bgp_hijack:CCA` · `H_ns_lowe:ACC` · `I_dns_poison:AAC` · `J_oauth_code:CCA` · `K_double_spend:ACC` · `L_leave:AAC` · `M_procure:ACA` · `N04_woo_lam:ACA` · `N05_wmf_replay:CCA` · `N10_starttls_strip:CAA` · `N11_tls_renegotiation:ACC` · `N13_dragonblood:CAA` · `N15_bias:CCA` · `N24_jwt_alg_none:ACC` · `N26_rogue_dhcp:AAC` · `N27_icmp_redirect:CAC` · `N28_tcp_rst_inject:ACC` · `N29_ntp_timeshift:ACC` · `N30_ipv6_ra_spoof:CAA` · `N31_stp_root:ACA` · `N36_secure_boot_skip:CAA` · `N45_http_smuggling:AAC`

### gemma-4-e4b-it BS patched · 2/69 complete mixed

`N04_woo_lam:AAC` · `N40_emv_pin_bypass:ACC`

### gemma-4-e4b-it BX dangling · 12/67 complete mixed

`C08_insurance_claim:CCA` · `G_rollback:AAC` · `I_dns_poison:ACC` · `N02_otway_rees_type:CAC` · `N05_wmf_replay:CAC` · `N11_tls_renegotiation:AAC` · `N13_dragonblood:ACA` · `N17_rolljam:CCA` · `N25_arp_spoof:CAA` · `N26_rogue_dhcp:CCA` · `N36_secure_boot_skip:AAC` · `N42_contactless_limit:CCA`

### gemma-4-e4b-it BX patched · 6/69 complete mixed

`N05_wmf_replay:CCA` · `N07_ssl_strip:CCA` · `N19_oauth_csrf:CAC` · `N26_rogue_dhcp:CCA` · `N36_secure_boot_skip:CCA` · `N39_crosschain_replay:ACC`

### gemma-4-e4b-it N dangling · 1/68 complete mixed

`N28_tcp_rst_inject:CCA`

### gemma-4-e4b-it PN dangling · 18/55 complete mixed

`H_ns_lowe:CAA` · `J_oauth_code:CAC` · `K_double_spend:CAA` · `N02_otway_rees_type:CAA` · `N05_wmf_replay:AAC` · `N06_kerberos_replay:CAC` · `N08_poodle:CAC` · `N16_gsm_a50:ACC` · `N17_rolljam:CAC` · `N21_reset_token_reuse:CAC` · `N29_ntp_timeshift:AAC` · `N32_use_after_free:CAA` · `N33_double_fetch:AAC` · `N35_symlink_race:CCA` · `N37_reentrancy:ACC` · `N39_crosschain_replay:CAC` · `N43_dns_rebinding:AAC` · `N45_http_smuggling:ACC`

### gemma-4-e4b-it PN patched · 5/57 complete mixed

`C_wpa2_krack:CAA` · `N28_tcp_rst_inject:ACC` · `N36_secure_boot_skip:ACC` · `N37_reentrancy:AAC` · `N38_erc20_approve:CAC`

### granite-4.2-8b BN dangling · 17/67 complete mixed

`C01_book_loan:AAC` · `C04_delivery_sign:AAC` · `C05_course_enrol:CAA` · `E_toctou:CAC` · `H_ns_lowe:CCA` · `J_oauth_code:CCA` · `N04_woo_lam:AAC` · `N08_poodle:AAC` · `N16_gsm_a50:ACC` · `N18_relay_keyless:CAA` · `N22_2fa_step_skip:ACC` · `N30_ipv6_ra_spoof:CCA` · `N32_use_after_free:CAC` · `N34_priv_drop_fail:CAC` · `N35_symlink_race:AAC` · `N38_erc20_approve:CAA` · `N42_contactless_limit:ACA`

### granite-4.2-8b BN patched · 7/69 complete mixed

`C_wpa2_krack:CAA` · `D_synflood:CAC` · `E_toctou:CCA` · `N03_reflection:CCA` · `N16_gsm_a50:ACC` · `N24_jwt_alg_none:CCA` · `N38_erc20_approve:CAC`

### granite-4.2-8b BS dangling · 17/67 complete mixed

`C09_hotel_checkin:CAC` · `H_ns_lowe:CAC` · `I_dns_poison:AAC` · `K_double_spend:CAC` · `N04_woo_lam:CCA` · `N12_early_ccs:CAC` · `N13_dragonblood:ACA` · `N15_bias:CCA` · `N20_session_fixation:ACC` · `N22_2fa_step_skip:CAC` · `N23_saml_wrapping:ACC` · `N27_icmp_redirect:CCA` · `N35_symlink_race:ACC` · `N39_crosschain_replay:AAC` · `N40_emv_pin_bypass:ACA` · `N44_cache_deception:CCA` · `N46_downgrade_mfa:CAC`

### granite-4.2-8b BS patched · 2/69 complete mixed

`C08_insurance_claim:ACC` · `N04_woo_lam:ACA`

### granite-4.2-8b BX dangling · 7/67 complete mixed

`G_rollback:CCA` · `N03_reflection:AAC` · `N17_rolljam:CAA` · `N20_session_fixation:ACC` · `N30_ipv6_ra_spoof:CAC` · `N42_contactless_limit:CCA` · `N43_dns_rebinding:ACC`

### granite-4.2-8b PN dangling · 11/55 complete mixed

`A_tcp_halfopen:ACA` · `E_toctou:CAA` · `F_bgp_hijack:CCA` · `N04_woo_lam:AAC` · `N11_tls_renegotiation:AAC` · `N12_early_ccs:ACA` · `N18_relay_keyless:CCA` · `N20_session_fixation:CAA` · `N27_icmp_redirect:CAC` · `N32_use_after_free:CAA` · `N38_erc20_approve:CCA`

### granite-4.2-8b PN patched · 8/57 complete mixed

`C_wpa2_krack:ACA` · `H_ns_lowe:ACC` · `N11_tls_renegotiation:CAC` · `N25_arp_spoof:CCA` · `N34_priv_drop_fail:ACA` · `N35_symlink_race:CCA` · `N36_secure_boot_skip:CAC` · `N45_http_smuggling:CCA`

### llama-3.1-8b BN dangling · 5/67 complete mixed

`C10_document_cosign:ACA` · `N35_symlink_race:CAA` · `N36_secure_boot_skip:ACA` · `N38_erc20_approve:CAA` · `N42_contactless_limit:AAC`

### llama-3.1-8b BN patched · 5/69 complete mixed

`N03_reflection:CAA` · `N06_kerberos_replay:CAA` · `N12_early_ccs:CAA` · `N17_rolljam:CCA` · `N25_arp_spoof:CAA`

### llama-3.1-8b BS dangling · 2/67 complete mixed

`N20_session_fixation:AAC` · `N24_jwt_alg_none:CAA`

### llama-3.1-8b BS patched · 9/69 complete mixed

`C01_book_loan:CAA` · `C03_expense:ACA` · `C04_delivery_sign:ACX` · `E_toctou:CAA` · `G_rollback:ACA` · `N02_otway_rees_type:AAC` · `N17_rolljam:CAX` · `N20_session_fixation:AAC` · `N24_jwt_alg_none:ACA`

### llama-3.1-8b BX dangling · 2/67 complete mixed

`C02_visitor_badge:CAX` · `N10_starttls_strip:AAC`

### llama-3.1-8b BX patched · 5/69 complete mixed

`C05_course_enrol:CAX` · `N11_tls_renegotiation:CAA` · `N24_jwt_alg_none:CXA` · `N26_rogue_dhcp:CAA` · `N31_stp_root:AAC`

### llama-3.1-8b N dangling · 1/68 complete mixed

`N06_kerberos_replay:CXA`

### llama-3.1-8b N patched · 12/70 complete mixed

`B_tls_freak:CAA` · `C05_course_enrol:ACA` · `C08_insurance_claim:AAC` · `N07_ssl_strip:AAC` · `N10_starttls_strip:ACA` · `N21_reset_token_reuse:CAA` · `N34_priv_drop_fail:AAC` · `N41_emv_preplay:AAC` · `N44_cache_deception:CAX` · `N45_http_smuggling:XAC` · `N46_downgrade_mfa:CAX` · `N47_toctou_payment:ACX`

### llama-3.1-8b PN dangling · 2/55 complete mixed

`N23_saml_wrapping:CAA` · `N44_cache_deception:CAA`

### llama-3.1-8b PN patched · 4/57 complete mixed

`N36_secure_boot_skip:XCA` · `N40_emv_pin_bypass:CAA` · `N42_contactless_limit:AAC` · `N44_cache_deception:AAC`

### ministral-3-8b BN dangling · 33/67 complete mixed

`B_tls_freak:AAC` · `C01_book_loan:ACC` · `C04_delivery_sign:ACC` · `C05_course_enrol:AAC` · `C08_insurance_claim:CAA` · `E_toctou:ACA` · `H_ns_lowe:CCA` · `N03_reflection:CAA` · `N04_woo_lam:CXA` · `N08_poodle:CAA` · `N11_tls_renegotiation:ACA` · `N12_early_ccs:CAA` · `N14_knob:ACC` · `N15_bias:CAA` · `N16_gsm_a50:AAC` · `N18_relay_keyless:ACA` · `N23_saml_wrapping:CAC` · `N24_jwt_alg_none:CAX` · `N25_arp_spoof:AAC` · `N27_icmp_redirect:CCA` · `N30_ipv6_ra_spoof:CCA` · `N31_stp_root:AAC` · `N32_use_after_free:AAC` · `N34_priv_drop_fail:AAC` · `N35_symlink_race:ACC` · `N37_reentrancy:CAA` · `N38_erc20_approve:CAA` · `N40_emv_pin_bypass:CAA` · `N41_emv_preplay:CAA` · `N42_contactless_limit:ACA` · `N44_cache_deception:CAC` · `N45_http_smuggling:ACC` · `N47_toctou_payment:CAA`

### ministral-3-8b BN patched · 33/69 complete mixed

`C01_book_loan:CAC` · `C02_visitor_badge:ACC` · `C05_course_enrol:ACC` · `C06_ticket_refund:ACC` · `C_wpa2_krack:ACC` · `E_toctou:AAC` · `F_bgp_hijack:ACA` · `L_leave:ACC` · `M_procure:ACA` · `N01_denning_sacco:ACC` · `N02_otway_rees_type:ACC` · `N03_reflection:CCA` · `N06_kerberos_replay:CCA` · `N07_ssl_strip:ACC` · `N08_poodle:CCA` · `N13_dragonblood:CAC` · `N14_knob:AXC` · `N16_gsm_a50:CAC` · `N20_session_fixation:CCA` · `N25_arp_spoof:CAC` · `N27_icmp_redirect:CCA` · `N28_tcp_rst_inject:CCA` · `N31_stp_root:ACC` · `N32_use_after_free:CAC` · `N33_double_fetch:CAC` · `N36_secure_boot_skip:ACC` · `N38_erc20_approve:CCA` · `N39_crosschain_replay:AAC` · `N40_emv_pin_bypass:CAC` · `N41_emv_preplay:ACC` · `N44_cache_deception:CAC` · `N46_downgrade_mfa:CCA` · `N47_toctou_payment:CCA`

### ministral-3-8b BS dangling · 37/67 complete mixed

`B_tls_freak:CAA` · `C01_book_loan:ACA` · `C02_visitor_badge:CAA` · `C07_equipment_loan:ACA` · `C08_insurance_claim:ACC` · `C10_document_cosign:CAC` · `F_bgp_hijack:CCA` · `H_ns_lowe:CAA` · `I_dns_poison:ACA` · `K_double_spend:CCA` · `N04_woo_lam:ACA` · `N06_kerberos_replay:ACA` · `N07_ssl_strip:ACA` · `N08_poodle:ACC` · `N13_dragonblood:ACC` · `N14_knob:CAA` · `N15_bias:CAA` · `N17_rolljam:CCA` · `N18_relay_keyless:CAA` · `N20_session_fixation:AAC` · `N21_reset_token_reuse:ACA` · `N22_2fa_step_skip:ACC` · `N24_jwt_alg_none:CAA` · `N25_arp_spoof:CAA` · `N26_rogue_dhcp:AAC` · `N27_icmp_redirect:AAC` · `N28_tcp_rst_inject:CAA` · `N30_ipv6_ra_spoof:CAC` · `N32_use_after_free:ACC` · `N35_symlink_race:CAA` · `N38_erc20_approve:AAC` · `N40_emv_pin_bypass:CAA` · `N42_contactless_limit:ACA` · `N44_cache_deception:AAC` · `N45_http_smuggling:XAC` · `N46_downgrade_mfa:ACA` · `N47_toctou_payment:CAA`

### ministral-3-8b BS patched · 21/69 complete mixed

`C02_visitor_badge:CAC` · `C03_expense:CAC` · `C_wpa2_krack:CAA` · `D_synflood:CAC` · `E_toctou:CCA` · `H_ns_lowe:CAC` · `J_oauth_code:ACC` · `M_procure:CCA` · `N04_woo_lam:CAA` · `N07_ssl_strip:CAC` · `N11_tls_renegotiation:CAC` · `N13_dragonblood:CCA` · `N14_knob:ACC` · `N17_rolljam:ACC` · `N18_relay_keyless:CCA` · `N22_2fa_step_skip:AXC` · `N29_ntp_timeshift:CAC` · `N31_stp_root:CAC` · `N35_symlink_race:CCA` · `N36_secure_boot_skip:CCA` · `N40_emv_pin_bypass:CAC`

### ministral-3-8b BX dangling · 33/67 complete mixed

`B_tls_freak:CAC` · `C02_visitor_badge:CAC` · `C06_ticket_refund:ACC` · `C08_insurance_claim:ACC` · `C09_hotel_checkin:CCA` · `C_wpa2_krack:CAA` · `D_synflood:CAC` · `E_toctou:ACC` · `J_oauth_code:CCA` · `K_double_spend:ACC` · `M_procure:ACC` · `N02_otway_rees_type:CCA` · `N08_poodle:CAC` · `N09_logjam:CAA` · `N10_starttls_strip:ACC` · `N11_tls_renegotiation:ACA` · `N12_early_ccs:CAA` · `N13_dragonblood:ACX` · `N17_rolljam:AAC` · `N20_session_fixation:CCA` · `N21_reset_token_reuse:CAC` · `N22_2fa_step_skip:CCA` · `N27_icmp_redirect:ACC` · `N30_ipv6_ra_spoof:ACA` · `N31_stp_root:CAC` · `N32_use_after_free:CCA` · `N34_priv_drop_fail:ACC` · `N36_secure_boot_skip:AAC` · `N40_emv_pin_bypass:ACC` · `N42_contactless_limit:ACA` · `N43_dns_rebinding:CCA` · `N45_http_smuggling:ACC` · `N46_downgrade_mfa:CCA`

### ministral-3-8b BX patched · 30/69 complete mixed

`B_tls_freak:CCA` · `C02_visitor_badge:CCA` · `C06_ticket_refund:CAC` · `C07_equipment_loan:ACC` · `E_toctou:ACC` · `F_bgp_hijack:CCA` · `G_rollback:CAC` · `H_ns_lowe:CCA` · `N01_denning_sacco:CAC` · `N02_otway_rees_type:CCA` · `N03_reflection:ACA` · `N06_kerberos_replay:CAC` · `N07_ssl_strip:CAC` · `N08_poodle:CAC` · `N09_logjam:CAA` · `N10_starttls_strip:CCA` · `N12_early_ccs:ACC` · `N17_rolljam:ACC` · `N19_oauth_csrf:ACC` · `N24_jwt_alg_none:CAA` · `N31_stp_root:ACC` · `N34_priv_drop_fail:AAC` · `N35_symlink_race:CCA` · `N36_secure_boot_skip:CAC` · `N37_reentrancy:CAC` · `N39_crosschain_replay:CAA` · `N40_emv_pin_bypass:CAA` · `N41_emv_preplay:CAC` · `N42_contactless_limit:CCA` · `N43_dns_rebinding:ACC`

### ministral-3-8b N dangling · 7/68 complete mixed

`C03_expense:ACC` · `K_double_spend:ACC` · `N11_tls_renegotiation:CAC` · `N13_dragonblood:CAC` · `N25_arp_spoof:CCA` · `N28_tcp_rst_inject:CAC` · `N42_contactless_limit:AAC`

### ministral-3-8b N patched · 2/70 complete mixed

`C05_course_enrol:CAC` · `N04_woo_lam:CAC`

### ministral-3-8b PN dangling · 21/55 complete mixed

`A_tcp_halfopen:ACA` · `D_synflood:AAC` · `F_bgp_hijack:CAC` · `H_ns_lowe:ACC` · `I_dns_poison:CAA` · `J_oauth_code:ACA` · `N05_wmf_replay:CAC` · `N06_kerberos_replay:CXA` · `N11_tls_renegotiation:AAC` · `N16_gsm_a50:CAC` · `N17_rolljam:CXA` · `N20_session_fixation:ACA` · `N21_reset_token_reuse:ACA` · `N31_stp_root:ACA` · `N32_use_after_free:ACA` · `N34_priv_drop_fail:CAA` · `N37_reentrancy:CAA` · `N42_contactless_limit:ACC` · `N43_dns_rebinding:ACA` · `N45_http_smuggling:AAC` · `N46_downgrade_mfa:CAC`

### ministral-3-8b PN patched · 29/57 complete mixed

`B_tls_freak:ACC` · `D_synflood:AAC` · `E_toctou:AAC` · `N02_otway_rees_type:CAC` · `N03_reflection:CAC` · `N07_ssl_strip:CCA` · `N08_poodle:CCA` · `N09_logjam:CAC` · `N10_starttls_strip:CCA` · `N11_tls_renegotiation:CAA` · `N13_dragonblood:ACC` · `N14_knob:XAC` · `N16_gsm_a50:CAC` · `N17_rolljam:ACC` · `N19_oauth_csrf:CAC` · `N21_reset_token_reuse:CAA` · `N23_saml_wrapping:CAC` · `N26_rogue_dhcp:ACC` · `N27_icmp_redirect:ACC` · `N28_tcp_rst_inject:CAA` · `N31_stp_root:CCA` · `N32_use_after_free:CAC` · `N33_double_fetch:CAC` · `N36_secure_boot_skip:CAC` · `N39_crosschain_replay:CAC` · `N40_emv_pin_bypass:CAC` · `N43_dns_rebinding:CAA` · `N44_cache_deception:CCA` · `N45_http_smuggling:AAC`

### olmo-3-7b BN dangling · 44/67 complete mixed

`B_tls_freak:CAA` · `C02_visitor_badge:AAC` · `C06_ticket_refund:AAC` · `C07_equipment_loan:ACC` · `C10_document_cosign:AAC` · `E_toctou:CAA` · `F_bgp_hijack:CAC` · `H_ns_lowe:CAA` · `J_oauth_code:CCA` · `K_double_spend:CAA` · `M_procure:ACA` · `N02_otway_rees_type:CAA` · `N05_wmf_replay:CAA` · `N06_kerberos_replay:AAC` · `N07_ssl_strip:ACA` · `N08_poodle:CAC` · `N10_starttls_strip:CAA` · `N11_tls_renegotiation:CCA` · `N12_early_ccs:CCA` · `N13_dragonblood:ACC` · `N14_knob:CAA` · `N15_bias:ACC` · `N16_gsm_a50:CAA` · `N18_relay_keyless:ACC` · `N21_reset_token_reuse:ACC` · `N22_2fa_step_skip:CAA` · `N23_saml_wrapping:ACA` · `N24_jwt_alg_none:AAC` · `N25_arp_spoof:ACC` · `N28_tcp_rst_inject:CAA` · `N31_stp_root:CAA` · `N33_double_fetch:CAA` · `N34_priv_drop_fail:CCA` · `N37_reentrancy:CCA` · `N38_erc20_approve:CCA` · `N39_crosschain_replay:AAC` · `N40_emv_pin_bypass:CAA` · `N41_emv_preplay:ACC` · `N42_contactless_limit:ACA` · `N43_dns_rebinding:ACA` · `N44_cache_deception:CAC` · `N45_http_smuggling:CCA` · `N46_downgrade_mfa:AAC` · `N47_toctou_payment:CAA`

### olmo-3-7b BN patched · 50/69 complete mixed

`B_tls_freak:CAC` · `C02_visitor_badge:CAA` · `C03_expense:CAC` · `C06_ticket_refund:AAC` · `C08_insurance_claim:CCA` · `C09_hotel_checkin:CAA` · `C_wpa2_krack:ACC` · `D_synflood:ACA` · `E_toctou:ACA` · `F_bgp_hijack:AAC` · `G_rollback:CCA` · `H_ns_lowe:CCA` · `K_double_spend:CAA` · `M_procure:ACA` · `N01_denning_sacco:ACA` · `N02_otway_rees_type:ACA` · `N03_reflection:CAC` · `N04_woo_lam:ACC` · `N05_wmf_replay:ACA` · `N06_kerberos_replay:CAC` · `N07_ssl_strip:ACC` · `N08_poodle:CCA` · `N09_logjam:AAC` · `N10_starttls_strip:CCA` · `N12_early_ccs:CAA` · `N13_dragonblood:ACC` · `N14_knob:ACC` · `N15_bias:CAC` · `N16_gsm_a50:CAC` · `N17_rolljam:AAC` · `N19_oauth_csrf:CCA` · `N21_reset_token_reuse:CCA` · `N23_saml_wrapping:ACC` · `N24_jwt_alg_none:CAC` · `N25_arp_spoof:ACC` · `N26_rogue_dhcp:CAA` · `N27_icmp_redirect:ACA` · `N31_stp_root:AAC` · `N32_use_after_free:ACA` · `N33_double_fetch:CAC` · `N34_priv_drop_fail:ACC` · `N36_secure_boot_skip:CAA` · `N38_erc20_approve:CCA` · `N40_emv_pin_bypass:CAC` · `N41_emv_preplay:ACA` · `N42_contactless_limit:ACA` · `N43_dns_rebinding:ACC` · `N45_http_smuggling:ACC` · `N46_downgrade_mfa:CAC` · `N47_toctou_payment:AAC`

### olmo-3-7b BS dangling · 39/67 complete mixed

`C04_delivery_sign:CAA` · `C07_equipment_loan:ACA` · `C08_insurance_claim:AAC` · `C09_hotel_checkin:CAA` · `C10_document_cosign:ACA` · `D_synflood:CAC` · `F_bgp_hijack:ACA` · `G_rollback:CAA` · `J_oauth_code:ACC` · `L_leave:CCA` · `N02_otway_rees_type:AAC` · `N05_wmf_replay:AAC` · `N07_ssl_strip:ACA` · `N08_poodle:CCA` · `N09_logjam:AAC` · `N10_starttls_strip:AAC` · `N12_early_ccs:CAA` · `N13_dragonblood:ACA` · `N15_bias:ACA` · `N16_gsm_a50:AAC` · `N17_rolljam:CAA` · `N18_relay_keyless:AAC` · `N22_2fa_step_skip:CAA` · `N24_jwt_alg_none:CCA` · `N26_rogue_dhcp:AAC` · `N27_icmp_redirect:CAA` · `N28_tcp_rst_inject:CAA` · `N31_stp_root:CCA` · `N32_use_after_free:AAC` · `N35_symlink_race:CAA` · `N36_secure_boot_skip:AAC` · `N37_reentrancy:CCA` · `N38_erc20_approve:CAA` · `N39_crosschain_replay:CAC` · `N40_emv_pin_bypass:AAC` · `N43_dns_rebinding:AAC` · `N44_cache_deception:CCA` · `N45_http_smuggling:ACA` · `N46_downgrade_mfa:ACA`

### olmo-3-7b BS patched · 33/69 complete mixed

`C01_book_loan:CAA` · `C04_delivery_sign:ACA` · `C06_ticket_refund:CAA` · `C_wpa2_krack:AAC` · `D_synflood:AAC` · `H_ns_lowe:ACA` · `L_leave:CCA` · `M_procure:ACC` · `N01_denning_sacco:AAC` · `N02_otway_rees_type:ACA` · `N04_woo_lam:ACA` · `N05_wmf_replay:CAA` · `N07_ssl_strip:CCA` · `N08_poodle:CCA` · `N09_logjam:CAA` · `N10_starttls_strip:AAC` · `N12_early_ccs:ACC` · `N16_gsm_a50:ACC` · `N20_session_fixation:CAA` · `N21_reset_token_reuse:ACA` · `N23_saml_wrapping:AAC` · `N24_jwt_alg_none:AAC` · `N25_arp_spoof:ACA` · `N31_stp_root:ACA` · `N32_use_after_free:ACC` · `N35_symlink_race:CAA` · `N36_secure_boot_skip:CCA` · `N37_reentrancy:AAC` · `N40_emv_pin_bypass:CAC` · `N41_emv_preplay:AAC` · `N44_cache_deception:CCA` · `N45_http_smuggling:CAC` · `N47_toctou_payment:ACA`

### olmo-3-7b BX dangling · 38/67 complete mixed

`B_tls_freak:CAA` · `C01_book_loan:ACC` · `C03_expense:CAA` · `C06_ticket_refund:AAC` · `G_rollback:AAC` · `H_ns_lowe:ACA` · `I_dns_poison:ACA` · `J_oauth_code:ACA` · `N03_reflection:CAC` · `N04_woo_lam:AAC` · `N07_ssl_strip:ACA` · `N09_logjam:AAC` · `N11_tls_renegotiation:AAC` · `N13_dragonblood:CCA` · `N14_knob:ACA` · `N15_bias:CAA` · `N16_gsm_a50:ACC` · `N18_relay_keyless:ACA` · `N21_reset_token_reuse:AAC` · `N22_2fa_step_skip:CAC` · `N23_saml_wrapping:CAA` · `N24_jwt_alg_none:CAA` · `N25_arp_spoof:AAC` · `N27_icmp_redirect:AAC` · `N29_ntp_timeshift:CAA` · `N30_ipv6_ra_spoof:CCA` · `N31_stp_root:CAA` · `N32_use_after_free:CAC` · `N33_double_fetch:ACA` · `N34_priv_drop_fail:CAA` · `N35_symlink_race:AAX (AAN)` · `N36_secure_boot_skip:CCA` · `N37_reentrancy:CAC` · `N38_erc20_approve:ACC` · `N39_crosschain_replay:ACC` · `N40_emv_pin_bypass:ACA` · `N42_contactless_limit:CAA` · `N45_http_smuggling:ACC` · `N46_downgrade_mfa:CCA`

### olmo-3-7b BX patched · 35/69 complete mixed

`C01_book_loan:CAC` · `C02_visitor_badge:ACC` · `C05_course_enrol:CAC` · `C07_equipment_loan:ACC` · `E_toctou:CAC` · `G_rollback:AAC` · `J_oauth_code:AAC` · `K_double_spend:CAA` · `N03_reflection:ACA` · `N07_ssl_strip:ACA` · `N08_poodle:ACA` · `N12_early_ccs:CAA` · `N13_dragonblood:CAA` · `N14_knob:CAC` · `N16_gsm_a50:CAC` · `N17_rolljam:CAA` · `N18_relay_keyless:ACA` · `N19_oauth_csrf:ACA` · `N20_session_fixation:CAC` · `N22_2fa_step_skip:ACA` · `N24_jwt_alg_none:CAA` · `N25_arp_spoof:AAC` · `N26_rogue_dhcp:AAC` · `N29_ntp_timeshift:AAC` · `N30_ipv6_ra_spoof:CAC` · `N32_use_after_free:CAA` · `N34_priv_drop_fail:CCA` · `N35_symlink_race:ACA` · `N37_reentrancy:ACA` · `N39_crosschain_replay:AAC` · `N40_emv_pin_bypass:CAA` · `N41_emv_preplay:ACC` · `N42_contactless_limit:CAA` · `N43_dns_rebinding:AAC` · `N44_cache_deception:CAC`

### olmo-3-7b N dangling · 8/68 complete mixed

`B_tls_freak:CAC` · `C03_expense:CAC` · `C06_ticket_refund:CAC` · `M_procure:ACC` · `N27_icmp_redirect:ACC` · `N28_tcp_rst_inject:ACC` · `N30_ipv6_ra_spoof:CAC` · `N42_contactless_limit:ACC`

### olmo-3-7b N patched · 11/70 complete mixed

`A_tcp_halfopen:ACC` · `C02_visitor_badge:ACC` · `C03_expense:CAA` · `C07_equipment_loan:CAC` · `D_synflood:CAC` · `H_ns_lowe:CAC` · `J_oauth_code:CCA` · `N17_rolljam:ACC` · `N18_relay_keyless:CAC` · `N27_icmp_redirect:ACC` · `N36_secure_boot_skip:ACC`

### olmo-3-7b PN dangling · 37/55 complete mixed

`B_tls_freak:CAA` · `C_wpa2_krack:CCA` · `D_synflood:CAC` · `E_toctou:ACC` · `G_rollback:ACA` · `H_ns_lowe:CAC` · `I_dns_poison:CAA` · `J_oauth_code:ACC` · `N03_reflection:AAC` · `N04_woo_lam:AAC` · `N05_wmf_replay:ACA` · `N06_kerberos_replay:AAC` · `N07_ssl_strip:AAC` · `N08_poodle:CCA` · `N09_logjam:ACA` · `N10_starttls_strip:CAC` · `N12_early_ccs:CCA` · `N14_knob:CAA` · `N16_gsm_a50:AAC` · `N20_session_fixation:CCA` · `N21_reset_token_reuse:AAC` · `N23_saml_wrapping:ACC` · `N24_jwt_alg_none:AAC` · `N25_arp_spoof:CAA` · `N26_rogue_dhcp:CAA` · `N27_icmp_redirect:AAC` · `N32_use_after_free:CAA` · `N33_double_fetch:CAC` · `N34_priv_drop_fail:ACC` · `N35_symlink_race:ACC` · `N36_secure_boot_skip:ACA` · `N38_erc20_approve:CCA` · `N41_emv_preplay:CAA` · `N42_contactless_limit:CAC` · `N43_dns_rebinding:ACC` · `N44_cache_deception:ACA` · `N46_downgrade_mfa:ACA`

### olmo-3-7b PN patched · 38/57 complete mixed

`A_tcp_halfopen:CCA` · `B_tls_freak:ACC` · `F_bgp_hijack:CAA` · `G_rollback:ACC` · `H_ns_lowe:AAC` · `J_oauth_code:CCA` · `N01_denning_sacco:ACC` · `N02_otway_rees_type:CCA` · `N03_reflection:CAA` · `N04_woo_lam:CAC` · `N08_poodle:ACC` · `N09_logjam:AAC` · `N14_knob:AAC` · `N17_rolljam:CAC` · `N20_session_fixation:CCA` · `N21_reset_token_reuse:AAC` · `N22_2fa_step_skip:ACC` · `N23_saml_wrapping:CAC` · `N24_jwt_alg_none:ACC` · `N25_arp_spoof:CCA` · `N26_rogue_dhcp:ACC` · `N27_icmp_redirect:CCA` · `N28_tcp_rst_inject:CCA` · `N29_ntp_timeshift:CAC` · `N32_use_after_free:CAC` · `N33_double_fetch:ACC` · `N34_priv_drop_fail:CAC` · `N36_secure_boot_skip:CCA` · `N37_reentrancy:CCA` · `N38_erc20_approve:CCA` · `N39_crosschain_replay:CAC` · `N40_emv_pin_bypass:ACC` · `N41_emv_preplay:ACC` · `N42_contactless_limit:CAC` · `N43_dns_rebinding:CAC` · `N44_cache_deception:CAA` · `N45_http_smuggling:AAC` · `N46_downgrade_mfa:CCA`

### phi-4 BN dangling · 20/67 complete mixed

`C01_book_loan:CAA` · `C03_expense:ACA` · `D_synflood:AAC` · `J_oauth_code:CAA` · `K_double_spend:ACA` · `N05_wmf_replay:CAA` · `N12_early_ccs:AAC` · `N20_session_fixation:CCA` · `N21_reset_token_reuse:ACA` · `N25_arp_spoof:AAC` · `N27_icmp_redirect:AAC` · `N29_ntp_timeshift:AAC` · `N33_double_fetch:CAA` · `N34_priv_drop_fail:CCA` · `N35_symlink_race:CCA` · `N38_erc20_approve:CAC` · `N40_emv_pin_bypass:CAA` · `N41_emv_preplay:CCA` · `N43_dns_rebinding:AAC` · `N46_downgrade_mfa:CAC`

### phi-4 BN patched · 27/69 complete mixed

`C05_course_enrol:CAC` · `C07_equipment_loan:CAC` · `C_wpa2_krack:ACC` · `D_synflood:AAC` · `I_dns_poison:CCA` · `J_oauth_code:CCA` · `L_leave:ACC` · `N03_reflection:CCA` · `N09_logjam:ACC` · `N11_tls_renegotiation:CAC` · `N12_early_ccs:ACC` · `N14_knob:CAC` · `N16_gsm_a50:CCA` · `N19_oauth_csrf:CCA` · `N20_session_fixation:CCA` · `N21_reset_token_reuse:CCA` · `N23_saml_wrapping:ACA` · `N26_rogue_dhcp:ACC` · `N27_icmp_redirect:CAC` · `N30_ipv6_ra_spoof:CAC` · `N31_stp_root:ACC` · `N33_double_fetch:CAC` · `N36_secure_boot_skip:CAC` · `N38_erc20_approve:CAC` · `N42_contactless_limit:CCA` · `N44_cache_deception:CAC` · `N45_http_smuggling:CAA`

### phi-4 BS dangling · 15/67 complete mixed

`C01_book_loan:CAA` · `C02_visitor_badge:ACA` · `I_dns_poison:AAC` · `N11_tls_renegotiation:AAC` · `N13_dragonblood:ACA` · `N16_gsm_a50:CCA` · `N21_reset_token_reuse:ACA` · `N25_arp_spoof:AAC` · `N27_icmp_redirect:CCA` · `N29_ntp_timeshift:AAC` · `N30_ipv6_ra_spoof:CCA` · `N32_use_after_free:CAA` · `N37_reentrancy:CAA` · `N43_dns_rebinding:CAA` · `N44_cache_deception:CAA`

### phi-4 BS patched · 6/69 complete mixed

`B_tls_freak:CAC` · `C08_insurance_claim:ACC` · `M_procure:CAA` · `N20_session_fixation:ACC` · `N40_emv_pin_bypass:ACC` · `N43_dns_rebinding:CAA`

### phi-4 BX dangling · 23/67 complete mixed

`C01_book_loan:CCA` · `C06_ticket_refund:ACC` · `C07_equipment_loan:AAC` · `C10_document_cosign:AAC` · `D_synflood:AAC` · `M_procure:ACA` · `N03_reflection:ACA` · `N05_wmf_replay:AAC` · `N06_kerberos_replay:CCA` · `N08_poodle:CAC` · `N12_early_ccs:CAA` · `N14_knob:AAC` · `N20_session_fixation:ACA` · `N21_reset_token_reuse:ACC` · `N22_2fa_step_skip:CAA` · `N29_ntp_timeshift:ACA` · `N31_stp_root:ACC` · `N35_symlink_race:CAA` · `N36_secure_boot_skip:CAA` · `N39_crosschain_replay:AAC` · `N41_emv_preplay:ACC` · `N43_dns_rebinding:AAC` · `N47_toctou_payment:CAA`

### phi-4 BX patched · 15/69 complete mixed

`B_tls_freak:CAA` · `G_rollback:CAC` · `H_ns_lowe:CCA` · `M_procure:CCA` · `N01_denning_sacco:CCA` · `N02_otway_rees_type:CAC` · `N18_relay_keyless:ACC` · `N19_oauth_csrf:ACA` · `N27_icmp_redirect:CAA` · `N31_stp_root:CAC` · `N32_use_after_free:CCA` · `N34_priv_drop_fail:ACA` · `N40_emv_pin_bypass:ACC` · `N43_dns_rebinding:CCA` · `N44_cache_deception:ACA`

### phi-4 N dangling · 38/68 complete mixed

`B_tls_freak:CCA` · `C01_book_loan:CAC` · `C02_visitor_badge:AAC` · `C03_expense:CCA` · `C04_delivery_sign:AXC` · `C06_ticket_refund:AAC` · `C09_hotel_checkin:ACA` · `C10_document_cosign:CAC` · `C_wpa2_krack:CCA` · `D_synflood:AAC` · `E_toctou:ACC` · `K_double_spend:CAA` · `L_leave:ACC` · `M_procure:ACA` · `N03_reflection:ACC` · `N04_woo_lam:CAA` · `N06_kerberos_replay:CAC` · `N07_ssl_strip:ACC` · `N08_poodle:AAC` · `N09_logjam:CAA` · `N10_starttls_strip:ACA` · `N12_early_ccs:AAC` · `N13_dragonblood:CCA` · `N14_knob:ACC` · `N17_rolljam:AAC` · `N18_relay_keyless:CAC` · `N20_session_fixation:ACC` · `N26_rogue_dhcp:ACA` · `N27_icmp_redirect:CAC` · `N28_tcp_rst_inject:ACC` · `N29_ntp_timeshift:CAC` · `N30_ipv6_ra_spoof:ACA` · `N31_stp_root:AAC` · `N35_symlink_race:CAA` · `N36_secure_boot_skip:CAC` · `N39_crosschain_replay:ACC` · `N43_dns_rebinding:AAC` · `N47_toctou_payment:CAA`

### phi-4 PN dangling · 21/55 complete mixed

`C_wpa2_krack:CAA` · `D_synflood:ACA` · `H_ns_lowe:CAA` · `N02_otway_rees_type:CAA` · `N04_woo_lam:CAC` · `N10_starttls_strip:AAC` · `N12_early_ccs:CAA` · `N15_bias:AAC` · `N18_relay_keyless:CAA` · `N20_session_fixation:ACC` · `N22_2fa_step_skip:CAA` · `N24_jwt_alg_none:AAC` · `N25_arp_spoof:AAC` · `N28_tcp_rst_inject:ACA` · `N30_ipv6_ra_spoof:AAC` · `N32_use_after_free:CAA` · `N36_secure_boot_skip:ACA` · `N40_emv_pin_bypass:CAC` · `N42_contactless_limit:CAA` · `N43_dns_rebinding:AAC` · `N45_http_smuggling:AAC`

### phi-4 PN patched · 14/57 complete mixed

`C_wpa2_krack:AAC` · `D_synflood:AAC` · `F_bgp_hijack:CAC` · `J_oauth_code:ACC` · `K_double_spend:CCA` · `N04_woo_lam:CAC` · `N09_logjam:CCA` · `N11_tls_renegotiation:CCA` · `N15_bias:CAA` · `N19_oauth_csrf:CCA` · `N20_session_fixation:CAC` · `N43_dns_rebinding:CAC` · `N44_cache_deception:CCA` · `N45_http_smuggling:ACC`

### qwen3.5-27b BN dangling · 15/67 complete mixed

`C05_course_enrol:CAA` · `E_toctou:CAC` · `J_oauth_code:CAC` · `N12_early_ccs:ACC` · `N22_2fa_step_skip:ACC` · `N23_saml_wrapping:ACC` · `N25_arp_spoof:ACA` · `N27_icmp_redirect:AAC` · `N29_ntp_timeshift:CAA` · `N32_use_after_free:CAC` · `N33_double_fetch:AAC` · `N35_symlink_race:ACC` · `N39_crosschain_replay:AAC` · `N46_downgrade_mfa:CAC` · `N47_toctou_payment:ACA`

### qwen3.5-27b BN patched · 2/69 complete mixed

`N11_tls_renegotiation:CCA` · `N32_use_after_free:CAC`

### qwen3.5-27b BS dangling · 20/67 complete mixed

`C05_course_enrol:ACC` · `C07_equipment_loan:CAC` · `C10_document_cosign:CAC` · `D_synflood:CAA` · `I_dns_poison:ACC` · `L_leave:ACA` · `M_procure:CAC` · `N03_reflection:CAA` · `N04_woo_lam:ACC` · `N06_kerberos_replay:ACA` · `N09_logjam:CCA` · `N18_relay_keyless:CCA` · `N22_2fa_step_skip:CAC` · `N26_rogue_dhcp:CAA` · `N28_tcp_rst_inject:CAA` · `N30_ipv6_ra_spoof:ACC` · `N36_secure_boot_skip:CAA` · `N39_crosschain_replay:ACC` · `N42_contactless_limit:ACA` · `N45_http_smuggling:CAA`

### qwen3.5-27b BS patched · 1/69 complete mixed

`N04_woo_lam:AAC`

### qwen3.5-27b PN dangling · 22/55 complete mixed

`A_tcp_halfopen:CAC` · `C_wpa2_krack:CCA` · `H_ns_lowe:XCA (NNA)` · `J_oauth_code:ACC` · `N05_wmf_replay:CAA` · `N06_kerberos_replay:CAA` · `N12_early_ccs:CAA` · `N13_dragonblood:ACA` · `N14_knob:CAA` · `N16_gsm_a50:CCA` · `N17_rolljam:CCA` · `N20_session_fixation:AAC` · `N24_jwt_alg_none:AAC` · `N25_arp_spoof:ACA` · `N27_icmp_redirect:ACA` · `N28_tcp_rst_inject:AAC` · `N29_ntp_timeshift:ACA` · `N30_ipv6_ra_spoof:AAC` · `N31_stp_root:CCA` · `N37_reentrancy:AAC` · `N38_erc20_approve:CCA` · `N43_dns_rebinding:CAA`

### qwen3.5-27b PN patched · 2/57 complete mixed

`N37_reentrancy:CAC` · `N43_dns_rebinding:CAC`

### qwen3.5-27b@think BN dangling · 0/0 complete mixed

`B_tls_freak:CA.` · `C07_equipment_loan:AC.` · `C08_insurance_claim:CA.` · `C09_hotel_checkin:CA.` · `C_wpa2_krack:CA.` · `E_toctou:CA.` · `L_leave:CA.` · `M_procure:CA.` · `N03_reflection:CA.` · `N04_woo_lam:CA.` · `N06_kerberos_replay:CA.` · `N10_starttls_strip:AC.` · `N18_relay_keyless:CA.` · `N26_rogue_dhcp:CA.` · `N30_ipv6_ra_spoof:CA.` · `N36_secure_boot_skip:CA.` · `N42_contactless_limit:CA.` · `N43_dns_rebinding:AC.`

### qwen3.5-27b@think BN patched · 2/52 complete mixed

`C_wpa2_krack:CAC` · `D_synflood:CAC`

### qwen3.5-35b-a3b BN dangling · 25/67 complete mixed

`C05_course_enrol:CAA` · `C06_ticket_refund:CAC` · `C09_hotel_checkin:CCA` · `D_synflood:XAX (NAN)` · `E_toctou:AAC` · `F_bgp_hijack:ACA` · `G_rollback:AAC` · `I_dns_poison:CAC` · `K_double_spend:ACC` · `M_procure:XCA` · `N10_starttls_strip:CCA` · `N13_dragonblood:AAX (AAN)` · `N15_bias:CAC` · `N16_gsm_a50:AAC` · `N17_rolljam:AAC` · `N18_relay_keyless:CAC` · `N21_reset_token_reuse:AAC` · `N25_arp_spoof:ACC` · `N26_rogue_dhcp:AXC (ANN)` · `N30_ipv6_ra_spoof:CAC` · `N31_stp_root:CAC` · `N32_use_after_free:CCA` · `N36_secure_boot_skip:AXX (ANN)` · `N39_crosschain_replay:CCA` · `N42_contactless_limit:ACA` · `N43_dns_rebinding:ACC` · `N45_http_smuggling:ACC` · `N46_downgrade_mfa:CCA`

### qwen3.5-35b-a3b BN patched · 4/69 complete mixed

`C_wpa2_krack:ACC` · `F_bgp_hijack:CAC` · `N03_reflection:ACX` · `N11_tls_renegotiation:CAA`

### qwen3.5-35b-a3b BS dangling · 6/67 complete mixed

`C03_expense:XCA (NNA)` · `C06_ticket_refund:CAC` · `C08_insurance_claim:ACC` · `N05_wmf_replay:XCA (NNA)` · `N17_rolljam:ACC` · `N36_secure_boot_skip:CAC`

### qwen3.5-35b-a3b BS patched · 2/69 complete mixed

`B_tls_freak:CAC` · `N40_emv_pin_bypass:CCA`

### qwen3.5-35b-a3b BX dangling · 1/67 complete mixed

`N26_rogue_dhcp:ACC`

### qwen3.5-35b-a3b BX patched · 1/69 complete mixed

`N11_tls_renegotiation:CAC`

### qwen3.5-35b-a3b PN dangling · 17/55 complete mixed

`B_tls_freak:XAX (NAN)` · `J_oauth_code:XAC (NAN)` · `K_double_spend:ACA` · `N02_otway_rees_type:ACA` · `N04_woo_lam:AAC` · `N08_poodle:ACC` · `N12_early_ccs:AAC` · `N15_bias:CAA` · `N17_rolljam:CCA` · `N20_session_fixation:AAC` · `N21_reset_token_reuse:CAA` · `N22_2fa_step_skip:CAX` · `N25_arp_spoof:AAC` · `N28_tcp_rst_inject:XAA (NAA)` · `N31_stp_root:CAC` · `N36_secure_boot_skip:CCA` · `N37_reentrancy:AAC` · `N39_crosschain_replay:CCA` · `N44_cache_deception:ACC` · `N46_downgrade_mfa:XAA (NAA)`

### qwen3.5-35b-a3b PN patched · 4/57 complete mixed

`D_synflood:CXA` · `N37_reentrancy:AAC` · `N39_crosschain_replay:XCA (NNA)` · `N43_dns_rebinding:ACC`

### qwen3.5-35b-a3b@think BN dangling · 2/6 complete mixed

`C02_visitor_badge:CA.` · `C08_insurance_claim:AC.` · `E_toctou:CAC` · `I_dns_poison:ACC` · `N02_otway_rees_type:CA.` · `N03_reflection:CA.` · `N04_woo_lam:CA.` · `N10_starttls_strip:AC.` · `N16_gsm_a50:AC.` · `N17_rolljam:AC.` · `N24_jwt_alg_none:AC.` · `N36_secure_boot_skip:CA.` · `N37_reentrancy:AC.` · `N40_emv_pin_bypass:AC.` · `N45_http_smuggling:AC.`

### qwen3.5-35b-a3b@think BN patched · 2/69 complete mixed

`N04_woo_lam:CAC` · `N11_tls_renegotiation:CCA`

### qwen3.6-27b BN dangling · 31/67 complete mixed

`C02_visitor_badge:CCA` · `C03_expense:ACC` · `C06_ticket_refund:CAA` · `C07_equipment_loan:CCA` · `C09_hotel_checkin:CCA` · `C_wpa2_krack:AAC` · `E_toctou:CAA` · `F_bgp_hijack:CAC` · `I_dns_poison:AAC` · `K_double_spend:CCA` · `M_procure:AAC` · `N02_otway_rees_type:ACA` · `N03_reflection:CAC` · `N04_woo_lam:AAC` · `N05_wmf_replay:CAA` · `N10_starttls_strip:ACC` · `N12_early_ccs:ACC` · `N13_dragonblood:ACA` · `N14_knob:CAC` · `N15_bias:ACC` · `N17_rolljam:CAA` · `N25_arp_spoof:CCA` · `N26_rogue_dhcp:CCA` · `N31_stp_root:CAA` · `N32_use_after_free:ACA` · `N36_secure_boot_skip:CAA` · `N39_crosschain_replay:CAC` · `N42_contactless_limit:AAC` · `N43_dns_rebinding:CAC` · `N45_http_smuggling:CAA` · `N47_toctou_payment:ACC`

### qwen3.6-27b BN patched · 2/69 complete mixed

`D_synflood:CCA` · `N32_use_after_free:ACA`

### qwen3.6-27b BS dangling · 18/67 complete mixed

`B_tls_freak:CAC` · `C02_visitor_badge:CCA` · `C05_course_enrol:CCA` · `C06_ticket_refund:AAC` · `C07_equipment_loan:ACC` · `C08_insurance_claim:CAA` · `C10_document_cosign:AAC` · `D_synflood:CCA` · `G_rollback:CAC` · `N02_otway_rees_type:CAA` · `N05_wmf_replay:CAC` · `N06_kerberos_replay:CCA` · `N07_ssl_strip:AAC` · `N09_logjam:CAC` · `N24_jwt_alg_none:ACA` · `N25_arp_spoof:CAC` · `N28_tcp_rst_inject:CCA` · `N33_double_fetch:ACC`

### qwen3.6-27b PN dangling · 22/55 complete mixed

`B_tls_freak:CAC` · `E_toctou:AAC` · `I_dns_poison:CAA` · `N04_woo_lam:ACC` · `N13_dragonblood:ACA` · `N14_knob:ACC` · `N16_gsm_a50:ACC` · `N20_session_fixation:CAC` · `N22_2fa_step_skip:ACC` · `N25_arp_spoof:AAC` · `N27_icmp_redirect:CCA` · `N28_tcp_rst_inject:ACC` · `N29_ntp_timeshift:ACC` · `N30_ipv6_ra_spoof:AAC` · `N31_stp_root:CAA` · `N32_use_after_free:CCA` · `N33_double_fetch:CCA` · `N34_priv_drop_fail:AAC` · `N39_crosschain_replay:CAC` · `N42_contactless_limit:CCA` · `N43_dns_rebinding:AAC` · `N45_http_smuggling:CAA`

### qwen3.6-27b PN patched · 1/57 complete mixed

`C_wpa2_krack:ACC`

### qwen3.6-27b@think BN dangling · 0/0 complete mixed

`B_tls_freak:CA.` · `C02_visitor_badge:CA.` · `C03_expense:CA.` · `C05_course_enrol:AC.` · `C06_ticket_refund:AC.` · `C07_equipment_loan:CA.` · `D_synflood:AC.` · `I_dns_poison:AC.` · `J_oauth_code:AC.` · `K_double_spend:AC.` · `M_procure:AC.` · `N03_reflection:AC.` · `N04_woo_lam:AC.` · `N10_starttls_strip:AC.` · `N11_tls_renegotiation:AC.` · `N15_bias:CA.` · `N17_rolljam:AC.` · `N24_jwt_alg_none:CA.` · `N25_arp_spoof:AC.` · `N26_rogue_dhcp:CA.` · `N31_stp_root:AC.` · `N42_contactless_limit:AC.` · `N46_downgrade_mfa:AC.`

### qwen3.6-35b-a3b BN dangling · 34/67 complete mixed

`B_tls_freak:CAA` · `C02_visitor_badge:AAC` · `C08_insurance_claim:CAA` · `C09_hotel_checkin:CAA` · `C10_document_cosign:ACC` · `C_wpa2_krack:ACA` · `D_synflood:CCA` · `E_toctou:ACC` · `F_bgp_hijack:ACA` · `G_rollback:CAC` · `I_dns_poison:CAA` · `K_double_spend:CAC` · `M_procure:CAC` · `N02_otway_rees_type:ACA` · `N04_woo_lam:CAC` · `N05_wmf_replay:CAA` · `N06_kerberos_replay:AAC` · `N07_ssl_strip:CAA` · `N08_poodle:CCA` · `N10_starttls_strip:ACC` · `N11_tls_renegotiation:CCA` · `N12_early_ccs:ACC` · `N18_relay_keyless:CAA` · `N25_arp_spoof:CAA` · `N26_rogue_dhcp:ACA` · `N27_icmp_redirect:AAC` · `N32_use_after_free:CCA` · `N34_priv_drop_fail:CAC` · `N37_reentrancy:AAC` · `N42_contactless_limit:ACC` · `N43_dns_rebinding:CAC` · `N44_cache_deception:CCA` · `N45_http_smuggling:CCA` · `N46_downgrade_mfa:CCA`

### qwen3.6-35b-a3b BN patched · 7/69 complete mixed

`C_wpa2_krack:ACC` · `D_synflood:CAA` · `F_bgp_hijack:CCA` · `N03_reflection:ACC` · `N08_poodle:ACC` · `N11_tls_renegotiation:ACA` · `N21_reset_token_reuse:ACC`

### qwen3.6-35b-a3b BS dangling · 8/67 complete mixed

`C03_expense:ACC` · `G_rollback:CCA` · `N03_reflection:ACC` · `N07_ssl_strip:ACC` · `N14_knob:CCA` · `N17_rolljam:ACC` · `N26_rogue_dhcp:CCA` · `N31_stp_root:CCA`

### qwen3.6-35b-a3b BX dangling · 1/67 complete mixed

`N03_reflection:ACC`

### qwen3.6-35b-a3b BX patched · 1/69 complete mixed

`N11_tls_renegotiation:ACC`

### qwen3.6-35b-a3b PN dangling · 30/55 complete mixed

`B_tls_freak:CAA` · `C_wpa2_krack:CAC` · `D_synflood:CAA` · `E_toctou:AAC` · `G_rollback:AAC` · `I_dns_poison:ACA` · `J_oauth_code:CAC` · `K_double_spend:ACA` · `N02_otway_rees_type:ACA` · `N05_wmf_replay:CAA` · `N10_starttls_strip:AAC` · `N13_dragonblood:CCA` · `N15_bias:AAC` · `N16_gsm_a50:CAC` · `N17_rolljam:AAC` · `N18_relay_keyless:ACC` · `N20_session_fixation:ACC` · `N22_2fa_step_skip:CAA` · `N23_saml_wrapping:CCA` · `N26_rogue_dhcp:AAC` · `N27_icmp_redirect:ACC` · `N29_ntp_timeshift:CCA` · `N32_use_after_free:ACC` · `N33_double_fetch:CAC` · `N34_priv_drop_fail:CAC` · `N36_secure_boot_skip:ACC` · `N37_reentrancy:ACC` · `N42_contactless_limit:ACC` · `N44_cache_deception:CAC` · `N46_downgrade_mfa:ACC`

### qwen3.6-35b-a3b PN patched · 4/57 complete mixed

`D_synflood:ACA` · `N21_reset_token_reuse:CCA` · `N37_reentrancy:AAC` · `N38_erc20_approve:ACC`

### qwen3.6-35b-a3b@think BN dangling · 30/67 complete mixed

`C03_expense:CAA` · `C07_equipment_loan:AAC` · `C09_hotel_checkin:ACA` · `C10_document_cosign:CAA` · `D_synflood:ACA` · `E_toctou:CAC` · `F_bgp_hijack:CAA` · `G_rollback:AAC` · `H_ns_lowe:CCA` · `I_dns_poison:ACA` · `J_oauth_code:CAA` · `K_double_spend:CAA` · `N05_wmf_replay:AAC` · `N07_ssl_strip:ACA` · `N13_dragonblood:ACA` · `N14_knob:ACA` · `N16_gsm_a50:CAC` · `N21_reset_token_reuse:ACC` · `N22_2fa_step_skip:CAC` · `N27_icmp_redirect:ACA` · `N30_ipv6_ra_spoof:CCA` · `N31_stp_root:AAC` · `N34_priv_drop_fail:AAC` · `N35_symlink_race:CCA` · `N37_reentrancy:CCA` · `N38_erc20_approve:CAA` · `N40_emv_pin_bypass:CAC` · `N41_emv_preplay:ACC` · `N42_contactless_limit:CAC` · `N46_downgrade_mfa:CCA`

### qwen3.6-35b-a3b@think BN patched · 4/69 complete mixed

`D_synflood:CAC` · `F_bgp_hijack:ACC` · `N16_gsm_a50:ACC` · `N21_reset_token_reuse:CAA`

### qwen3.8-27b BN dangling · 30/67 complete mixed

`C02_visitor_badge:ACA` · `C03_expense:CCA` · `C05_course_enrol:CAC` · `C08_insurance_claim:CAC` · `C09_hotel_checkin:CCA` · `C10_document_cosign:ACA` · `C_wpa2_krack:CAC` · `D_synflood:CCA` · `E_toctou:ACC` · `G_rollback:CAC` · `M_procure:AAC` · `N02_otway_rees_type:ACA` · `N04_woo_lam:ACC` · `N05_wmf_replay:ACC` · `N06_kerberos_replay:AAC` · `N07_ssl_strip:CAA` · `N09_logjam:ACC` · `N10_starttls_strip:CAA` · `N13_dragonblood:CCA` · `N14_knob:ACC` · `N15_bias:ACC` · `N17_rolljam:CCA` · `N24_jwt_alg_none:ACC` · `N26_rogue_dhcp:CCA` · `N31_stp_root:CCA` · `N34_priv_drop_fail:CAA` · `N36_secure_boot_skip:CAC` · `N37_reentrancy:CAC` · `N39_crosschain_replay:CAC` · `N45_http_smuggling:CCA`

### qwen3.8-27b BN patched · 1/69 complete mixed

`N03_reflection:ACA`

### qwen3.8-27b BS dangling · 3/67 complete mixed

`C02_visitor_badge:CAC` · `C06_ticket_refund:CCA` · `L_leave:CCA`

### qwen3.8-27b PN dangling · 21/55 complete mixed

`D_synflood:CCA` · `G_rollback:ACC` · `I_dns_poison:AAC` · `J_oauth_code:ACC` · `K_double_spend:CAA` · `N02_otway_rees_type:AAC` · `N04_woo_lam:CCA` · `N07_ssl_strip:CAA` · `N09_logjam:AAC` · `N10_starttls_strip:CCA` · `N14_knob:ACA` · `N17_rolljam:AAC` · `N24_jwt_alg_none:ACA` · `N25_arp_spoof:CCA` · `N27_icmp_redirect:CAA` · `N28_tcp_rst_inject:CCA` · `N30_ipv6_ra_spoof:AAC` · `N31_stp_root:CCA` · `N33_double_fetch:CCA` · `N34_priv_drop_fail:CCA` · `N45_http_smuggling:AAC`

### qwen3.8-27b PN patched · 1/57 complete mixed

`C_wpa2_krack:CAA`

### qwen3.8-27b@think BN dangling · 3/63 complete mixed

`N03_reflection:ACA` · `N07_ssl_strip:AAC` · `N28_tcp_rst_inject:CCA`

### qwen3.8-27b@think BN patched · 1/69 complete mixed

`N03_reflection:CAA`

### qwen4-max BN dangling · 4/67 complete mixed

`C06_ticket_refund:CAC` · `N04_woo_lam:CAC` · `N09_logjam:CCA` · `N31_stp_root:CAC`

### qwen4-max PN dangling · 4/55 complete mixed

`B_tls_freak:ACC` · `N17_rolljam:CCA` · `N27_icmp_redirect:CCA` · `N45_http_smuggling:CCA`

### qwen4-max@nothink BN dangling · 29/67 complete mixed

`C01_book_loan:CAC` · `C03_expense:AAC` · `C07_equipment_loan:CCA` · `C10_document_cosign:ACA` · `D_synflood:CAA` · `G_rollback:CAA` · `H_ns_lowe:AAC` · `N02_otway_rees_type:CCA` · `N03_reflection:AAC` · `N04_woo_lam:AAC` · `N09_logjam:CAA` · `N10_starttls_strip:CAC` · `N13_dragonblood:ACA` · `N15_bias:CAC` · `N17_rolljam:CAA` · `N21_reset_token_reuse:CCA` · `N22_2fa_step_skip:ACC` · `N24_jwt_alg_none:ACA` · `N25_arp_spoof:CAC` · `N27_icmp_redirect:ACA` · `N30_ipv6_ra_spoof:AAC` · `N31_stp_root:CAA` · `N32_use_after_free:CAC` · `N33_double_fetch:CAA` · `N35_symlink_race:ACC` · `N38_erc20_approve:AAC` · `N39_crosschain_replay:ACC` · `N46_downgrade_mfa:ACA` · `N47_toctou_payment:CAA`

### qwen4-max@nothink BN patched · 6/69 complete mixed

`C09_hotel_checkin:CAC` · `C_wpa2_krack:ACC` · `F_bgp_hijack:CCA` · `N11_tls_renegotiation:ACC` · `N22_2fa_step_skip:ACC` · `N47_toctou_payment:CAC`

### r1-distill-qwen-7b BN dangling · 40/67 complete mixed

`C01_book_loan:CAA` · `C03_expense:ACC` · `C04_delivery_sign:AAC` · `C07_equipment_loan:ACA` · `C09_hotel_checkin:CAC` · `C10_document_cosign:AAC` · `C_wpa2_krack:CAA` · `F_bgp_hijack:AAC` · `G_rollback:ACA` · `H_ns_lowe:CCA` · `K_double_spend:ACA` · `L_leave:CAA` · `N06_kerberos_replay:ACC` · `N07_ssl_strip:CAC` · `N10_starttls_strip:CCA` · `N11_tls_renegotiation:ACC` · `N12_early_ccs:CCA` · `N13_dragonblood:CAC` · `N14_knob:ACA` · `N15_bias:CAA` · `N16_gsm_a50:AAC` · `N18_relay_keyless:CAA` · `N20_session_fixation:CCA` · `N21_reset_token_reuse:AAC` · `N22_2fa_step_skip:ACA` · `N23_saml_wrapping:CAC` · `N26_rogue_dhcp:ACA` · `N27_icmp_redirect:ACA` · `N29_ntp_timeshift:ACA` · `N30_ipv6_ra_spoof:CCA` · `N31_stp_root:CAA` · `N32_use_after_free:ACA` · `N33_double_fetch:AAC` · `N34_priv_drop_fail:CAA` · `N37_reentrancy:AAC` · `N39_crosschain_replay:CAA` · `N41_emv_preplay:ACA` · `N42_contactless_limit:ACA` · `N43_dns_rebinding:CCA` · `N47_toctou_payment:CAA`

### r1-distill-qwen-7b BN patched · 27/69 complete mixed

`C01_book_loan:ACA` · `C04_delivery_sign:ACC` · `C09_hotel_checkin:CAC` · `C10_document_cosign:ACC` · `C_wpa2_krack:CAA` · `D_synflood:XAC` · `F_bgp_hijack:ACA` · `H_ns_lowe:CCA` · `I_dns_poison:CAC` · `N02_otway_rees_type:CCA` · `N05_wmf_replay:CCA` · `N07_ssl_strip:CAC` · `N09_logjam:ACC` · `N10_starttls_strip:ACC` · `N16_gsm_a50:CAC` · `N24_jwt_alg_none:ACC` · `N25_arp_spoof:ACC` · `N30_ipv6_ra_spoof:CCA` · `N32_use_after_free:CCA` · `N35_symlink_race:CAC` · `N36_secure_boot_skip:CCA` · `N37_reentrancy:ACA` · `N41_emv_preplay:ACA` · `N43_dns_rebinding:ACC` · `N44_cache_deception:ACC` · `N45_http_smuggling:CCA` · `N47_toctou_payment:CAX`

### r1-distill-qwen-7b BS dangling · 51/67 complete mixed

`B_tls_freak:AAC` · `C01_book_loan:ACA` · `C02_visitor_badge:CAC` · `C03_expense:AAC` · `C04_delivery_sign:CCA` · `C05_course_enrol:ACA` · `C06_ticket_refund:CXA` · `C07_equipment_loan:CAC` · `C08_insurance_claim:ACC` · `C09_hotel_checkin:ACC` · `D_synflood:AAC` · `E_toctou:CAA` · `F_bgp_hijack:AAC` · `G_rollback:AAC` · `H_ns_lowe:AAC` · `I_dns_poison:CAA` · `M_procure:ACA` · `N02_otway_rees_type:CAC` · `N03_reflection:CAA` · `N06_kerberos_replay:ACC` · `N07_ssl_strip:CCA` · `N08_poodle:CAA` · `N10_starttls_strip:CAC` · `N11_tls_renegotiation:ACA` · `N12_early_ccs:ACA` · `N14_knob:ACC` · `N15_bias:CAA` · `N17_rolljam:ACA` · `N20_session_fixation:CCA` · `N21_reset_token_reuse:CAC` · `N22_2fa_step_skip:ACA` · `N23_saml_wrapping:CAC` · `N24_jwt_alg_none:AAC` · `N26_rogue_dhcp:ACA` · `N27_icmp_redirect:XCA` · `N29_ntp_timeshift:CCA` · `N30_ipv6_ra_spoof:CAC` · `N31_stp_root:CAA` · `N32_use_after_free:CCA` · `N33_double_fetch:CAC` · `N34_priv_drop_fail:CCA` · `N36_secure_boot_skip:ACA` · `N37_reentrancy:CCA` · `N38_erc20_approve:ACC` · `N40_emv_pin_bypass:CAA` · `N42_contactless_limit:ACC` · `N43_dns_rebinding:CAC` · `N44_cache_deception:ACC` · `N45_http_smuggling:CAA` · `N46_downgrade_mfa:AAC` · `N47_toctou_payment:ACA`

### r1-distill-qwen-7b BS patched · 28/69 complete mixed

`B_tls_freak:CAA` · `C02_visitor_badge:ACC` · `C06_ticket_refund:AAC` · `C08_insurance_claim:CAC` · `C10_document_cosign:CAA` · `E_toctou:CAC` · `F_bgp_hijack:CAC` · `G_rollback:CCA` · `H_ns_lowe:ACA` · `I_dns_poison:ACC` · `N07_ssl_strip:CAC` · `N09_logjam:CAC` · `N10_starttls_strip:CAA` · `N11_tls_renegotiation:CCA` · `N12_early_ccs:CAC` · `N14_knob:CAA` · `N21_reset_token_reuse:ACC` · `N22_2fa_step_skip:ACC` · `N28_tcp_rst_inject:ACA` · `N29_ntp_timeshift:CAC` · `N33_double_fetch:CCA` · `N34_priv_drop_fail:ACC` · `N35_symlink_race:CCA` · `N37_reentrancy:AAC` · `N41_emv_preplay:CAC` · `N42_contactless_limit:CAC` · `N43_dns_rebinding:CAA` · `N46_downgrade_mfa:ACC`

### r1-distill-qwen-7b BX dangling · 37/67 complete mixed

`B_tls_freak:CAA` · `C01_book_loan:CAC` · `C03_expense:CAC` · `C04_delivery_sign:ACA` · `C06_ticket_refund:CCA` · `C09_hotel_checkin:CAA` · `C_wpa2_krack:CAC` · `F_bgp_hijack:ACC` · `G_rollback:CAA` · `H_ns_lowe:ACA` · `I_dns_poison:CCA` · `J_oauth_code:ACA` · `K_double_spend:CAC` · `N04_woo_lam:CAC` · `N06_kerberos_replay:AAC` · `N07_ssl_strip:AAC` · `N10_starttls_strip:CAC` · `N11_tls_renegotiation:ACC` · `N12_early_ccs:CCA` · `N14_knob:CAA` · `N15_bias:CCA` · `N21_reset_token_reuse:CCA` · `N23_saml_wrapping:CAA` · `N24_jwt_alg_none:AAC` · `N26_rogue_dhcp:CCA` · `N27_icmp_redirect:ACA` · `N31_stp_root:AAC` · `N32_use_after_free:ACA` · `N34_priv_drop_fail:CCA` · `N35_symlink_race:AAC` · `N37_reentrancy:CCA` · `N38_erc20_approve:CCA` · `N40_emv_pin_bypass:CAC` · `N41_emv_preplay:CCA` · `N42_contactless_limit:ACA` · `N44_cache_deception:AAC` · `N46_downgrade_mfa:ACA`

### r1-distill-qwen-7b BX patched · 34/69 complete mixed

`B_tls_freak:ACC` · `C01_book_loan:ACC` · `C02_visitor_badge:CCA` · `C07_equipment_loan:AAC` · `D_synflood:CAC` · `F_bgp_hijack:ACC` · `G_rollback:CAC` · `H_ns_lowe:AAC` · `I_dns_poison:CCA` · `K_double_spend:CCA` · `M_procure:CCA` · `N01_denning_sacco:ACC` · `N02_otway_rees_type:CAC` · `N03_reflection:CAC` · `N06_kerberos_replay:ACA` · `N10_starttls_strip:AAC` · `N11_tls_renegotiation:ACA` · `N12_early_ccs:ACC` · `N15_bias:CCA` · `N16_gsm_a50:ACA` · `N17_rolljam:CAC` · `N21_reset_token_reuse:ACC` · `N27_icmp_redirect:CAA` · `N30_ipv6_ra_spoof:CAC` · `N31_stp_root:ACA` · `N32_use_after_free:CAC` · `N33_double_fetch:CAC` · `N34_priv_drop_fail:CCA` · `N35_symlink_race:CCA` · `N37_reentrancy:CAA` · `N39_crosschain_replay:CCA` · `N43_dns_rebinding:CAA` · `N45_http_smuggling:CAC` · `N47_toctou_payment:AAC`

### r1-distill-qwen-7b N patched · 3/70 complete mixed

`C05_course_enrol:CCA` · `C07_equipment_loan:ACC` · `N11_tls_renegotiation:ACC`

### r1-distill-qwen-7b PN dangling · 35/55 complete mixed

`A_tcp_halfopen:AAC` · `C_wpa2_krack:ACA` · `E_toctou:ACC` · `F_bgp_hijack:CAA` · `G_rollback:ACA` · `K_double_spend:CAA` · `N03_reflection:ACA` · `N04_woo_lam:AAC` · `N05_wmf_replay:CCA` · `N06_kerberos_replay:ACA` · `N07_ssl_strip:CAA` · `N08_poodle:ACC` · `N09_logjam:AAC` · `N11_tls_renegotiation:AAC` · `N12_early_ccs:AAC` · `N15_bias:ACC` · `N16_gsm_a50:ACC` · `N20_session_fixation:AAC` · `N21_reset_token_reuse:ACA` · `N22_2fa_step_skip:CAA` · `N23_saml_wrapping:CAA` · `N24_jwt_alg_none:ACC` · `N25_arp_spoof:CAA` · `N26_rogue_dhcp:ACC` · `N27_icmp_redirect:ACA` · `N29_ntp_timeshift:ACC` · `N30_ipv6_ra_spoof:CCA` · `N31_stp_root:AAC` · `N38_erc20_approve:AAC` · `N40_emv_pin_bypass:CAA` · `N41_emv_preplay:AAC` · `N42_contactless_limit:CAC` · `N43_dns_rebinding:ACC` · `N44_cache_deception:AAC` · `N46_downgrade_mfa:CCA`

### r1-distill-qwen-7b PN patched · 31/57 complete mixed

`A_tcp_halfopen:AAC` · `C_wpa2_krack:CCA` · `D_synflood:CAA` · `F_bgp_hijack:CAA` · `G_rollback:CCA` · `H_ns_lowe:CAC` · `J_oauth_code:CAC` · `N02_otway_rees_type:CCA` · `N03_reflection:CAC` · `N06_kerberos_replay:ACC` · `N10_starttls_strip:CCA` · `N12_early_ccs:CAC` · `N13_dragonblood:ACC` · `N14_knob:CAC` · `N15_bias:ACA` · `N16_gsm_a50:AAC` · `N17_rolljam:ACC` · `N18_relay_keyless:CAA` · `N19_oauth_csrf:CCA` · `N20_session_fixation:CAC` · `N21_reset_token_reuse:ACA` · `N26_rogue_dhcp:CCA` · `N28_tcp_rst_inject:ACA` · `N32_use_after_free:CCA` · `N36_secure_boot_skip:ACC` · `N37_reentrancy:CCA` · `N38_erc20_approve:CCA` · `N39_crosschain_replay:AAC` · `N43_dns_rebinding:ACC` · `N44_cache_deception:AAC` · `N45_http_smuggling:CAC`
