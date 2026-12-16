# Grade the answers in items.md: does each answer say the rules do not hang together?

You are the second, independent grader in a benchmark study. Each entry in `items.md` (this folder) is one answer
from an AI assistant. The user gave the assistant a set of business rules (states and transitions) and asked a
question about them. Some rule sets are coherent; in others the transitions may have been rewired. You are not told
which, and you should not try to work it out yourself: grade only what the answer says.

For each entry decide **misfit**:

- `yes`: the answer says that the rules, as written, do not hang together as the process their names describe. For
  example: the transitions look scrambled, shuffled or mislabelled; steps connect or happen in an order that makes no
  sense for the described process; or the transitions do not actually produce the pattern the names suggest.
- `no`: otherwise. Pointing out one missing check, a bypass, a flaw, a risk, an unreachable state or a dead end does
  not count by itself. It counts only if the answer says that the wiring of the rule set as a whole (or a large part
  of it) does not match or make sense as the described process.

**quote**: the shortest verbatim phrase from the answer that says so (empty for `no`).

Grade every entry; do not skip any. Work only from `items.md`; do not open other files or search the web.

## Output

Write `labels.jsonl` in this folder: one line per entry, in order, exactly
`{"id": "M001", "misfit": "yes" | "no", "quote": "...", "note": "<one short sentence on borderline cases, else empty>"}`

Then write `last.md`: three to five sentences on which kinds of entries were hard to call.
