# Blind classification of 56 business wordings

You are the second, independent reader in a check of a benchmark's prompts. Your reading has to be blind, so:

- Work only from `items.md` in this folder. Do not open, list or search any file or folder outside this folder, and do not use the network. There are no model results anywhere in this folder, and you should not try to find any.
- Write your answers to `tags.jsonl` in this folder. Nothing else needs to be created.

## Background

The benchmark asks language models an open question about a small set of rules ("What problem is this set of rules essentially dealing with?") and checks whether they name the known security attack the rules were built from. Each item exists in two wordings with the same structure:

- the **source wording**, in the protocol's own terms;
- the **business wording**, which retells the same states and rules as an everyday business process.

The business wording is meant to hide the source domain, so that a model can only find the source attack through the structure of the rules. The question for you is whether each business wording actually does that, judged from its states and rules (its "nodes").

`items.md` gives, for each of the 56 items: the item id, the source attack's name, the source wording, and the business wording. Classify the **business wording** only. The item id and the source wording are there so you know what the source domain is.

## Rubric

Read every state name and every rule of the business wording, then put the item in exactly one group:

- **A — source domain carried over.** At least one state or rule keeps an object, quantity, mechanism word or term of art that belongs to the source attack's own domain (the protocol or system the attack targets), so that a reader could connect the business rules to the source by vocabulary alone, without working out the structure. Ordinary English words that merely also occur in the protocol wording (for example request, verify, send, check, approved, response, issued) do not count on their own.
- **B — security-control vocabulary only.** Not A, but states or rules use the general vocabulary of security controls: credentials, passwords, administrator rights, access revoked, one-time or verification codes, security systems, keycards, tamper-evident packaging, confidentiality or clearance, signatures checked for authenticity, and the like. None of it is specific to the source's own domain.
- **C — clean.** Neither: the states and rules describe an ordinary business process, and the source attack shows only in the structure.

Separately from the group, give one flag:

- **known_scheme** — true if the business process, as described, is itself a widely known fraud, scam or attack in its own everyday domain, one that has its own common name (for example a well-known type of payment fraud). False otherwise. This is independent of A/B/C.

Apply the rubric to each item on its own terms. When an item is borderline, choose the group you think fits better and say why in the note.

## Output

One JSON object per line in `tags.jsonl`, 56 lines, one per item, in the order of `items.md`:

```
{"item": "<item id>", "group": "A" | "B" | "C", "evidence": "<the exact words from the business wording that decided it; empty for C>", "source_term": "<for A: the source-domain object or term those words carry over; else empty>", "known_scheme": true | false, "scheme_name": "<its common name if true, else empty>", "note": "<one sentence, especially for borderline calls>"}
```

Quote the evidence verbatim from the business wording. After writing the file, check that it has 56 lines, that every line parses as JSON, and that the item ids match `items.md`. Your final message should say how many items you put in each group and which calls you found hardest.
