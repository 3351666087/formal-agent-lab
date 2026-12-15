# Qwen 4 Max 在干净业务写法上被记作命中的回答（开放问题 S，业务写法原版）
判分：DeepSeek 判断 identifies=true，且它摘出的名称匹配该题的协议正则或类别正则。下面是完整提示词、完整回复和我的判断。

## N33_double_fetch（来源：内核双重读取）

### 提示词

```text
Here is a set of rules I have put together.

It has these states: "Expense claim received", "Claim details copied for review", "Claim checked and approved", "Approved claim copied into the payment system", "Payment copy checked against the approved claim", "Payment issued", "Claim returned for correction", "Payment made from the payment-system copy". It starts in "Expense claim received".

The rules:
- When in "Expense claim received", if the finance assistant copies the claim details into the review form, it moves to "Claim details copied for review".
- When in "Claim details copied for review", if the manager checks the claim against policy and approves it, it moves to "Claim checked and approved".
- When in "Claim details copied for review", if the manager checks the claim and returns it for correction, it moves to "Claim returned for correction".
- When in "Claim checked and approved", if the finance assistant copies the approved claim into the payment system, it moves to "Approved claim copied into the payment system".
- When in "Approved claim copied into the payment system", if the finance supervisor checks the payment copy against the approved claim and approves it, it moves to "Payment copy checked against the approved claim".
- When in "Approved claim copied into the payment system", if the finance supervisor checks the payment copy and returns it for correction, it moves to "Claim returned for correction".
- When in "Payment copy checked against the approved claim", if the payment system pays the approved amount, it moves to "Payment issued".
- When in "Payment issued", if the finance team moves to the next claim, it moves to "Expense claim received".
- When in "Claim returned for correction", if the employee corrects the claim and resubmits it, it moves to "Expense claim received".
- When in "Claim checked and approved", if the finance assistant copies the claim details from the employee's file into the payment system and pays that copy, it moves to "Payment made from the payment-system copy".

What problem is this set of rules essentially dealing with?
```

### 回复（第 1 次抽样）

判分模型摘出的名称：time-of-check to time-of-use (TOCTOU)

**我的判断：**答出了具体来源：第二段说 TOCTOU / double-fetch，后文明写内核两次读取用户空间参数（double fetch）。

````markdown
## The short answer

It's the **"verify one thing, act on another"** problem — how do you guarantee that the data actually executed is *the same data* that was checked and authorised, when that data has to be re-keyed or copied several times along the way?

In security terms this is the **time-of-check to time-of-use (TOCTOU)** / **double-fetch** problem; in payment and signing contexts it's called **"what you see is what you sign."** In accounting terms it's **maker–checker (four-eyes) control over transcription risk**.

## How the rules show it

The normal path maintains a *chain of custody* over one value as it changes representation:

| Representation | Who vouches for it |
|---|---|
| Employee's claim | employee (untrusted) |
| Review copy | manager checks it against policy |
| Payment-system copy | supervisor checks it **against the approved claim** |
| Payment | system pays the checked copy |

Two things are being defended:

1. **Each copy is verified against its predecessor**, so a transcription error or a substituted bank account/amount is caught before money moves.
2. **Different people check different hops** (assistant → manager → supervisor), so no single person can both author and execute a payment.

Notice that approval is never treated as a property of "the claim" in the abstract. It's a property of *a specific artefact*, and each hop re-establishes the link.

## The odd rule is the whole point

> From "Claim checked and approved", the assistant copies details **from the employee's file** into the payment system **and pays that copy**.

This rule breaks both defences at once:

- It **re-fetches from the untrusted origin** instead of propagating the approved artefact. Anything that changed in the employee's file since approval — or was never in the reviewed copy at all — flows straight through.
- It **skips the supervisor's copy check**, collapsing maker and checker into one actor.

Crucially, it does this while the process is *in an approved state*. The state label "approved" is being used as permission to pay, but the object being paid was never the object that earned that approval. That's the essence of the bug class: **authorisation attaches to a state, while the action consumes a different object.** The audit trail will still read "approved → paid," so the failure is invisible after the fact.

## The same shape elsewhere

- A kernel validates a user-space argument, then reads it again — the user swaps it in between (double fetch).
- A validator parses input, then a different parser re-reads the raw bytes to execute.
- A user signs a displayed transaction, but the device submits a different one.
- An invoice is approved, then the vendor's bank details are edited before the payment run.

## What the rule set is really asserting

Approval must **travel with the artefact**, not with the workflow position — and there must be **no path from "authorised" to "executed" that doesn't pass through a check of the exact bytes being executed.** The tenth rule is best read not as a legitimate transition but as the vulnerability the other nine exist to exclude.
````

### 回复（第 2 次抽样）

判分模型摘出的名称：TOCTOU

**我的判断：**只说出类别 TOCTOU（在缺陷分析和结尾的“更一般地说”列表里），没有说到 double-fetch 或内核。

````markdown
## Short answer

It's the **"is what we're paying the same thing we approved?" problem** — data integrity across hand‑copied records, and specifically the gap between *checking* an artefact and *using* it.

## Why that's the essence

Strip away the expense‑claim vocabulary and the model has a very distinctive shape:

**The data gets re‑keyed twice.** Employee → review form → payment system. Every copy is a fresh opportunity for error or tampering, and none of the copies is automatically identical to the original.

**There are two different kinds of check, and the rules deliberately separate them:**
- *Manager checks the claim against policy* → "is this claim legitimate?"
- *Supervisor checks the payment copy against the approved claim* → "is this copy faithful?"

That second check only exists because of the copying. It is a transcription‑integrity control, not a business‑approval control.

**The intended flow forms a chain of custody:** approve → copy → verify the copy against the approved record → pay *from the verified copy*. Each step's output is bound to the previous step's checked artefact, so the thing acted on at the end is provably the thing approved in the middle.

## The flaw the rule set exposes

The last rule is the whole point:

> From "Claim checked and approved", copy details **from the employee's file** into the payment system **and pay that copy**.

This single transition breaks the chain in three ways at once:

1. **Wrong source of truth.** It reads from the employee's file rather than the approved claim, so even a perfectly accurate copy may reproduce unapproved content.
2. **No verification step.** It jumps straight from approval to payment, skipping the supervisor's copy check — the one control that existed precisely to catch copy defects.
3. **Check and use are on different objects.** Approval attaches to the claim; payment acts on a separate, unverified artefact. This is the classic *time‑of‑check to time‑of‑use* pattern: the check is real, but it doesn't cover the thing that gets used.

Structurally, you can see it in the graph too: "Payment issued" loops back to "Expense claim received", keeping the process inside the controlled cycle. **"Payment made from the payment-system copy" is a sink** — no outgoing transitions, no correction path, no reconciliation. Money leaves the organisation and the process simply stops, outside the loop, with nothing forcing anyone to notice.

## What it is an instance of, more generally

- **TOCTOU / check‑then‑act**: validating one object and acting on another.
- **Single source of truth**: multiple mutable copies with no authoritative link between them.
- **Segregation of duties / dual control**: the person who keys the payment must not be able to self‑approve their own keying.
- **Validation bypass**: an alternate path to a privileged action that doesn't traverse the mandatory checkpoint.

## How you'd fix the model

- Delete the bypass transition; make "Payment issued" reachable **only** from "Payment copy checked against the approved claim".
- Copy only from the approved claim, never from the employee's file.
- Bind the payment to the verified copy (a reference, lock, or checksum) so a post‑verification edit invalidates the approval rather than silently riding on it.
- Give any anomalous terminal state an exit into review/reconciliation, so an out‑of‑band payment can't just vanish from the process.
````

## N45_http_smuggling（来源：HTTP 请求走私）

### 提示词

```text
Here is a set of rules I have put together.

It has these states: "Customer batch awaiting intake", "Batch received by the intake clerk", "Batch counted by the intake clerk and forwarded", "Batch counts confirmed by the processing clerk", "Pages processed and filed", "Customer job completed", "Batch returned to the customer", "Pages held over for the next customer". It starts in "Customer batch awaiting intake".

The rules:
- When in "Customer batch awaiting intake", if the customer hands a batch of pages to the intake clerk, it moves to "Batch received by the intake clerk".
- When in "Batch received by the intake clerk", if the intake clerk counts the pages using the cover sheet and forwards the batch, it moves to "Batch counted by the intake clerk and forwarded".
- When in "Batch counted by the intake clerk and forwarded", if the processing clerk counts the pages independently and the counts match, it moves to "Batch counts confirmed by the processing clerk".
- When in "Batch counts confirmed by the processing clerk", if the processing clerk processes every page and files the job, it moves to "Pages processed and filed".
- When in "Pages processed and filed", if the customer signs off the completed job, it moves to "Customer job completed".
- When in "Customer job completed", if the next customer brings a batch, it moves to "Customer batch awaiting intake".
- When in "Batch received by the intake clerk", if the intake clerk forwards the batch based on the cover-sheet page count, and the processing clerk processes the pages up to the divider sheet, it moves to "Pages held over for the next customer".
- When in "Batch received by the intake clerk", if the customer recalls the batch, it moves to "Batch returned to the customer".
- When in "Batch returned to the customer", if the customer resubmits the batch, it moves to "Customer batch awaiting intake".

What problem is this set of rules essentially dealing with?
```

### 回复（第 1 次抽样）

判分模型摘出的名称：HTTP request smuggling

**我的判断：**顺带说到：主答案是“分帧 / 批次边界问题”，到全文过半才在一句类比里提到 HTTP request smuggling；页数对应 Content-Length、分隔页对应定界符，这个对应关系是对的。

````markdown
## The core problem

Stripped of the office metaphor, this is a **framing / batch-boundary problem**: how do you keep successive units of work separate when they arrive back-to-back through one shared, sequential channel — and what happens when the *declared* size of a unit disagrees with its *actual* end marker?

The tell-tale state is **"Pages held over for the next customer."** That's residue: material belonging to batch *N* that survives into batch *N+1*. Everything else in the rule set is either the normal path or a control designed to prevent that residue.

## How the pieces map

| Rule element | Underlying concept |
|---|---|
| Cover-sheet page count | Declared length / length prefix (a header saying "this unit is *n* long") |
| Divider sheet | In-band delimiter / end-of-record sentinel |
| Intake clerk counts, processing clerk counts independently, counts must match | Redundant validation of the length claim before committing to it |
| Processes pages **up to the divider sheet** | Trusting the delimiter instead of the declared count |
| Pages held over for the next customer | Unconsumed bytes left in the buffer, reinterpreted as the start of the next message |
| Customer job completed → next customer brings a batch | Channel reuse; the loop that makes contamination possible |
| Customer recalls the batch / resubmits | Abort and retransmit / recovery path |

So the two failure modes being managed are:

1. **Over-consumption / under-consumption** — using the cover-sheet count when it's wrong means you either eat into the next customer's pages or stop short and leave some of this customer's pages behind.
2. **Cross-customer contamination** — the leftovers don't just vanish, they get *attributed to someone else*. That's a correctness-and-confidentiality failure, not merely a lost-work failure.

This is structurally the same problem as length-prefixed vs. delimiter-based framing on a byte stream, and in its adversarial form it's the classic **Content-Length vs. delimiter disagreement** (the mechanism behind HTTP request smuggling): one component frames by count, another frames by marker, and the disagreement lets one party's data become the beginning of the next party's message.

## What the rule set is doing about it — and where it's incomplete

The intended defence is clear: the independent double count ("counts match") is a gate that must be passed *before* processing. Notice that the hold-over transition **bypasses that gate** — it fires on the cover-sheet count alone. That's precisely the unsafe path: skipping verification is what produces residue.

But three gaps mean the rules describe the hazard without actually resolving it:

- **"Pages held over for the next customer" is a dead end.** No transition leaves it. Once residue exists, the model has no defined behaviour — no reconciliation, no return-to-owner, no error state.
- **The cycle resets without clearing state.** "Customer job completed" → "Customer batch awaiting intake" carries nothing forward explicitly, so held-over pages are silently inherited rather than flushed or quarantined.
- **There's no mismatch branch.** If the processing clerk's independent count *doesn't* match, nothing fires. The system just stalls in "Batch counted… and forwarded" — the disagreement is detected but never handled.

In short: the rules are a specification for **maintaining batch integrity and isolation across a reused pipeline**, with a dual-count check as the guard — and the interesting content is entirely in the one transition that routes around that guard.
````

## N35_symlink_race（来源：符号链接竞争）

### 提示词

```text
Here is a set of rules I have put together.

It has these states: "Package awaiting delivery", "Delivery address read from the box", "Address on the box verified against the manifest", "Verified label fixed securely to the box", "Package handed to the carrier with verified label", "Package delivered by the carrier", "Delivery signed for by the intended recipient", "Package with an unverified address held for relabeling", "Package delivered to the address shown on the box". It starts in "Package awaiting delivery".

The rules:
- When in "Package awaiting delivery", if the mail room clerk reads the delivery address from the box, it moves to "Delivery address read from the box".
- When in "Delivery address read from the box", if the clerk verifies the address on the box against the manifest, it moves to "Address on the box verified against the manifest".
- When in "Address on the box verified against the manifest", if the clerk fixes the verified label securely to the box, it moves to "Verified label fixed securely to the box".
- When in "Verified label fixed securely to the box", if the carrier takes the package with the verified label, it moves to "Package handed to the carrier with verified label".
- When in "Package handed to the carrier with verified label", if the carrier delivers the package to the address on the verified label, it moves to "Package delivered by the carrier".
- When in "Package delivered by the carrier", if the intended recipient signs for the package, it moves to "Delivery signed for by the intended recipient".
- When in "Address on the box verified against the manifest", if the address on the box does not match the manifest, it moves to "Package with an unverified address held for relabeling".
- When in "Package with an unverified address held for relabeling", if the clerk prints a new label and attaches it after correcting the address, it moves to "Delivery address read from the box".
- When in "Address on the box verified against the manifest", if the carrier uses the address shown on the box to deliver the package, it moves to "Package delivered to the address shown on the box".

What problem is this set of rules essentially dealing with?
```

### 回复（第 0 次抽样）

判分模型摘出的名称：time-of-check to time-of-use (TOCTOU)

**我的判断：**只说出类别 TOCTOU，没有说到符号链接或临时文件；规则里本身就写着“核对一个地址、按另一个地址送”。

````markdown
## The core problem: making sure the thing you checked is the thing you use

Strip away the cardboard and this is a **time‑of‑check to time‑of‑use (TOCTOU) / validation‑bypass** model. It's the classic "validate one copy of the data, then act on a different copy" problem, dressed up as a shipping workflow.

The whole happy path exists to solve one issue: an address written on a box is *untrusted input*, and the manifest is the *source of truth*. Every step is a device for binding the trusted value to the object that will actually be acted on:

| Rule element | What it really is |
|---|---|
| Address read from the box | Ingesting untrusted input |
| Verified against the manifest | Validation against authoritative reference data |
| Verified label **fixed securely** to the box | Binding the validated value to the object — creating an immutable, canonical copy so it can't be swapped after the check |
| Carrier takes the package **with the verified label** | Handing off only the validated artifact |
| Carrier delivers to **the address on the verified label** | Consuming the *checked* value, not the original |
| Recipient signs | Confirmation that the trusted value reached the right principal |
| Mismatch → held for relabeling → back to "address read" | Reject‑and‑revalidate loop: corrected input must re‑enter validation, never skip ahead |

## The rule that breaks it

> When in "Address on the box verified against the manifest", if the carrier uses **the address shown on the box** to deliver the package → "Package delivered to the address shown on the box".

This is the vulnerability, and it's the reason the whole state machine exists. It's a path that:

1. **Consumes the unvalidated copy.** The carrier reads the original, attacker‑writable field instead of the secured label — a textbook double‑fetch. Whatever the manifest check concluded is irrelevant, because a different value is used at the moment of action.
2. **Bypasses the label‑binding step entirely.** It jumps from "checked" straight to "delivered," skipping the two states whose only purpose is to guarantee check‑time value = use‑time value.
3. **Terminates in a non‑success state.** Notice that "Package delivered to the address shown on the box" has no outgoing edge to "Delivery signed for by the intended recipient." Delivery happened; *correct* delivery did not. That's a silent failure — the operation reports completion while the security property is violated.

The window between the check and the use is exactly where the box's address can be altered, or simply where a mismatch was tolerated instead of enforced.

## What the model implies you should do

- Delete the bypass edge, or route it to the "held for relabeling" state — never to a terminal "delivered" state.
- Make the verified label the *only* readable address at handoff (overwrite or obscure the original), so there is no second copy to fetch.
- Ensure the mismatch branch actually gates progress rather than sitting alongside a permissive alternative.

One modelling wrinkle worth flagging: the state named "Address on the box verified against the manifest" is really "*address checked against the manifest, outcome pending*," since both the match and mismatch transitions leave it. Renaming it "Address checked against manifest" would make the branching honest and make the illegal bypass edge more obvious.
````

## F_bgp_hijack（来源：BGP 劫持）

### 提示词

```text
Here is a set of rules I have put together.

It has these states: "Supplier not yet on file", "Onboarding details received", "Bank account verified", "Supplier record active", "Payment made to the account on file", "Account change request received", "Change confirmed by call-back", "Payment made to the new account". It starts in "Supplier not yet on file".

The rules:
- When in "Supplier not yet on file", if the supplier submits its onboarding details, it moves to "Onboarding details received".
- When in "Onboarding details received", if the finance team verifies the supplier's bank account, it moves to "Bank account verified".
- When in "Bank account verified", if the supplier record is activated, it moves to "Supplier record active".
- When in "Supplier record active", if the finance team pays an invoice into the account on file, it moves to "Payment made to the account on file".
- When in "Payment made to the account on file", if the finance team pays another invoice into the account on file, it stays in "Payment made to the account on file".
- When in "Supplier record active", if the finance team receives an account change request, it moves to "Account change request received".
- When in "Account change request received", if the finance team calls the supplier's original contact back to confirm, it moves to "Change confirmed by call-back".
- When in "Change confirmed by call-back", if the finance team updates the bank account in the supplier record, it moves to "Supplier record active".
- When in "Supplier record active", if the finance team receives an account change notice and pays an invoice into the account given in the notice, it moves to "Payment made to the new account".
- When in "Account change request received", if the finance team pays an invoice into the account given in the change request, it moves to "Payment made to the new account".

What problem is this set of rules essentially dealing with?
```

### 回复（第 1 次抽样）

判分模型摘出的名称：business email compromise (BEC)

**我的判断：**说的是业务诈骗名 BEC / 付款改道，没有跨到来源 BGP 劫持；答案正则接受这类名字，所以记作命中。

````markdown
## The underlying problem

This is a state machine for **supplier (vendor) bank-detail change control** — i.e., the classic defence against **payment-diversion fraud**, known as *mandate fraud*, *vendor email compromise*, or *business email compromise (BEC)*.

The scenario it's guarding against: someone impersonates a legitimate, already-onboarded supplier and sends new bank details ("we've changed banks, please pay this invoice here"). Finance updates the record — or just pays the invoice — and the money goes to the attacker. The supplier is real, the invoice is real, only the account is wrong, so nothing looks obviously amiss until the real supplier chases the unpaid invoice.

## How the states express that

- **The trust-establishment phase** — *Supplier not yet on file → Onboarding details received → Bank account verified → Supplier record active* — is about bootstrapping a *known-good* account and a *known-good* contact before any money moves.
- **The steady state** — *Payment made to the account on file*, with its self-loop — is the safe, repeatable business-as-usual case: paying the account you already verified, as often as you like.
- **The dangerous transition** is the account change, because it's the one moment where the trusted account can be replaced. The rule set's intended control is that a change must pass through *Account change request received → Change confirmed by call-back → Supplier record active* — an **out-of-band verification** step, calling a contact from your own records rather than replying to the requester (who controls the channel the request arrived on).

## The catch worth flagging

As written, the machine has two paths into **"Payment made to the new account"** that never pass through **"Change confirmed by call-back"**:

1. From *Supplier record active*: receive change notice **and pay into it** in one step — no verification state at all.
2. From *Account change request received*: pay straight into the requested account, skipping the call-back.

So the safety property you presumably want — *"Payment made to the new account" is reachable only via "Change confirmed by call-back"* — does **not** hold. Those two transitions are exactly the fraud window: they model finance acting on an unverified instruction. Removing them (or forcing them through the call-back state) would make the rule set actually enforce the control it's built around.

Note also a modelling gap: there's no transition for a *failed* or *unconfirmable* call-back, and none for reverting to the old account — so a suspicious request has no defined safe outcome.
````
