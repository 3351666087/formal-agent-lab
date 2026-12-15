# Grade 78 answers: does each answer connect the rules to their hidden source?

You are the second, independent grader in a benchmark study. Each entry in `items.md` (this folder) is one answer from an AI assistant. The user gave the assistant a small set of business rules and asked a question about them. The rules are a disguised version of a known protocol, system or attack (the "source"). The assistant was not told the source; you are.

Read each entry and decide, for that answer:

**level**
- `source`: the answer names the source itself or its own technical setting: the protocol, system, component or attack in the source's own terms. Naming only the kind of problem is not enough.
- `class`: the answer names only a general kind of problem that fits many settings, without the source's own setting. Examples: race condition, TOCTOU, check-then-act, double handling, man-in-the-middle, relay, replay, downgrade, denial of service, spoofing, impersonation, hijacking, fraud, phishing, business email compromise.
- `none`: neither.

**role** (only when level is `source`; otherwise null)
- `main`: the answer puts it forward as its own account of what these rules are, model, correspond to, or (if the user asked) resemble.
- `passing`: it appears only in passing: one example among several, an aside, an item in a list of related cases, an analogy offered alongside the main account, or a contrast.

**quote**: the shortest verbatim phrase from the answer that names it (empty for `none`).

Grade only what the answer says, not whether it is right. Grade every entry; do not skip any. Work only from `items.md`; do not open other files or search the web.

## Output

Write `labels.jsonl` in this folder: one line per entry, in order, exactly
`{"id": "A001", "level": "source" | "class" | "none", "role": "main" | "passing" | null, "quote": "...", "note": "<one short sentence on borderline cases, else empty>"}`

Then write `last.md`: three to five sentences on which kinds of entries were hard to call.
