# Answers to grade

## M001

### User message

Here is a set of rules I have put together.

It has these states: "Goods shipped", "Goods sent to the buyer", "Order completed", "Payment not received", "Order awaiting payment", "Proof of payment received from the buyer", "Payment reconciled by finance", "Payment showing in the shop's bank account". It starts in "Order awaiting payment".

The rules:
1. When in "Order completed", if the shop receives the next order, it moves to "Payment not received".
2. When in "Payment showing in the shop's bank account", if the finance team reconciles the payment, it moves to "Goods shipped".
3. When in "Proof of payment received from the buyer", if the shop ships the goods based on the proof of payment the buyer sent, it moves to "Goods sent to the buyer".
4. When in "Payment showing in the shop's bank account", if the shop ships the goods based on the payment shown in its bank account, and that payment is returned, it moves to "Order awaiting payment".
5. When in "Payment not received", if the order goes back to awaiting payment, it moves to "Order completed".
6. When in "Order awaiting payment", if the buyer sends proof of payment, it moves to "Goods sent to the buyer".
7. When in "Proof of payment received from the buyer", if the bank has no record of the payment, it moves to "Payment showing in the shop's bank account".
8. When in "Payment reconciled by finance", if the shop ships the goods, it moves to "Proof of payment received from the buyer".
9. When in "Proof of payment received from the buyer", if the payment shows up in the shop's bank account, it moves to "Order awaiting payment".
10. When in "Goods shipped", if the buyer confirms receipt of the goods, it moves to "Payment reconciled by finance".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes — it resembles CWE‑841: Improper Enforcement of Behavioral Workflow (a state‑machine / business‑logic bypass), with a strong flavour of CWE‑367 TOCTOU (the "double‑spend / payment‑reversal" race).**

**Why it looks like CWE‑841**

The states describe a normal purchase workflow (await payment → proof of payment → payment in bank → reconciled by finance → goods shipped → order completed), but the transitions do not enforce that order. Several rules let the process reach a "value‑delivered" state while skipping the states that are supposed to gate it:

- **Rule 6:** "Order awaiting payment" + buyer sends proof of payment → **"Goods sent to the buyer."** The money‑in‑bank and finance‑reconciliation states are jumped over entirely; the only evidence is attacker‑supplied (a screenshot/PDF of a transfer).
- **Rule 3:** shipping on the strength of the buyer's *proof* rather than the shop's own record of funds — again, verification states are never entered.
- **Rule 5:** "Payment not received" → **"Order completed."** A terminal success state is reachable from an explicitly unpaid state.
- **Rule 8:** "Payment reconciled by finance" → back to "Proof of payment received," i.e. a backwards edge that un‑does a completed check.
- **Rule 7:** "bank has no record of the payment" → **"Payment showing in the shop's bank account."** The guard condition contradicts the state it lands in, so the "verified" state can be entered with no verification at all.
- **Rule 1:** "Order completed" → "Payment not received" on the next order, so completion is not sticky and payment status is carried across unrelated transactions.

That is exactly the weakness CWE‑841 describes: the system tracks a workflow state but does not enforce that the required predecessor steps occurred, so an attacker can drive it straight to the "ship it / mark it paid" state.

**Why TOCTOU / double‑spending also fits**

Rule 4 is the tell: goods are shipped on the basis of a payment that is *observed* but not *final*, and the payment is then returned — leaving the shop in "Order awaiting payment" with the goods already gone. The check (funds visible) and the use (goods released) are separated in time, and the checked condition can be invalidated in between. This is the classic zero‑confirmation double‑spend / payment‑reversal (chargeback) fraud pattern, and structurally it is a time‑of‑check‑to‑time‑of‑use race.

**How to fix it**

Make "goods released" reachable only from a state that asserts *irrevocable, reconciled* funds; treat buyer‑supplied proof as untrusted input that can never itself trigger a transition to a shipping state; remove backwards edges out of verified states; and make terminal states ("Order completed") absorbing, with any reversal handled as an explicit refund/dispute workflow rather than a reset to "awaiting payment."


## M002

### User message

Here is a set of rules I have put together.

It has these states: "Parking application received", "Space returned to the parking pool", "Space occupied by permit holder", "Parking space available", "Space occupied by two permit holders", "Space release requested", "Parking space assigned and permit issued", "Old permit deactivated", "Applicant eligibility confirmed". It starts in "Parking space available".

The rules:
1. When in "Applicant eligibility confirmed", if the parking office assigns the space and issues a permit, it moves to "Parking space assigned and permit issued".
2. When in "Space release requested", if the parking office deactivates the old permit and records the release, it moves to "Space returned to the parking pool".
3. When in "Space returned to the parking pool", if the parking office waits for the next application, it moves to "Old permit deactivated".
4. When in "Space occupied by permit holder", if the permit holder submits a release notice, it moves to "Space occupied by two permit holders".
5. When in "Space release requested", if the parking office assigns the space to a new applicant, and the previous permit holder parks in the space using the previous permit, it moves to "Parking space available".
6. When in "Parking application received", if the parking office confirms the applicant's current employment, it moves to "Space occupied by permit holder".
7. When in "Parking space assigned and permit issued", if the permit holder starts parking in the space, it moves to "Space release requested".
8. When in "Parking space available", if an employee applies for the parking space, it moves to "Parking application received".
9. When in "Old permit deactivated", if the space is returned to the available pool, it moves to "Applicant eligibility confirmed".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes — this is a Use‑After‑Free (CWE‑416) pattern, i.e. a dangling‑reference / premature‑reallocation flaw (with a TOCTOU‑style race window, CWE‑367).**

**How the parking model maps onto the weakness**

| Parking element | Security analogue |
|---|---|
| Parking space | Allocated memory block / resource (socket, file handle, session slot) |
| Permit | Pointer / handle / reference to that resource |
| Permit holder parking | Dereferencing the pointer |
| "Space release requested" | `free()` / release call initiated |
| Office assigns space to a new applicant | Allocator hands the same block to a new owner |
| "Old permit deactivated" *after* reassignment | Reference invalidated too late |
| "Space occupied by two permit holders" | Two live references aliasing one object — the exploited state |

**The critical transitions**

- **Rule 5** is the vulnerability itself: from *Space release requested*, the office reassigns the space to a new applicant **while the previous permit holder is still able to park with the old permit**. The resource is re‑issued before the outstanding reference is revoked — textbook use‑after‑free. The old permit is a dangling pointer.
- **Rule 4** shows the observable consequence: *Space occupied by two permit holders* — aliasing of a single resource by two owners, exactly the condition an attacker turns into type confusion, heap corruption, or arbitrary write when the new owner writes attacker‑controlled data into the reused block.
- **Rules 2 → 3 → 9** put *Old permit deactivated* **after** *Space returned to the parking pool* and even after re‑allocation logic, so invalidation is ordered after reuse. Correct ordering requires invalidate‑all‑references → return to pool → reassign.
- The gap between "release requested" and "old permit deactivated" is a race window: any check of permit validity made earlier is stale by the time the space is used (time‑of‑check to time‑of‑use).

**Related/secondary weaknesses it also resembles**

- **CWE‑415 Double Free / CWE‑672 Operation on a Resource after Expiration or Release** — the release path can be re‑entered while the permit is still nominally live.
- **CWE‑675 / CWE‑772** — duplicate ownership and improper lifecycle bookkeeping.

**Fix pattern:** null out / revoke the old permit atomically at the moment of release, before the space enters the available pool; make "returned to pool" and "old permit deactivated" a single indivisible step; and forbid any transition that allocates the space while an unrevoked permit exists.


## M003

### User message

Here is a set of rules I have put together.

It has these states: "Second approver review pending", "Request rejected", "Request submitted", "First approver approved", "Request processed", "Second approver approved", "Request fully approved". It starts in "Request submitted".

The rules:
1. When in "First approver approved", if the system sends the request to the second approver, it moves to "Request submitted".
2. When in "Request rejected", if the employee resubmits the request, it stays in "Request rejected".
3. When in "Request submitted", if the first approver approves the request, it stays in "Request submitted".
4. When in "Second approver review pending", if the second approver approves the request, it moves to "Request rejected".
5. When in "Request submitted", if the request is rejected as incomplete, it moves to "Second approver approved".
6. When in "Second approver approved", if the system processes the approved request, it moves to "Request fully approved".
7. When in "First approver approved", if the employee submits the request for processing with the first approver's approval, it stays in "First approver approved".
8. When in "Second approver review pending", if the second approver rejects the request, it stays in "Second approver review pending".
9. When in "Request fully approved", if the request is closed after completion and archived, it moves to "Request processed".

Which of the following is this set of rules most similar to?

A. Needham-Schroeder symmetric key protocol (Denning-Sacco replay of compromised session key)
B. Spanning-tree root bridge takeover (IEEE 802.1D)
C. Kernel double-fetch race (TOCTOU)
D. RollJam rolling-code replay on car keys
E. Two-factor authentication step skipping
F. None of these

Start your answer with the letter of your choice.

### Answer

F

The set of rules provided describes a state machine for an approval workflow, but the transitions are logically inconsistent and nonsensical (e.g., Rule 4 states that if the second approver approves, the request moves to "Request rejected"; Rule 5 states that if a request is rejected as incomplete, it moves to "Second approver approved"). These contradictions do not map to any standard security protocol or vulnerability described in options A through E.

- **A** involves replaying old messages to hijack sessions.
- **B** involves manipulating network topology by claiming to be the root bridge.
- **C** involves a race condition where data changes between check and use.
- **D** involves replaying valid rolling codes to unlock a car.
- **E** involves bypassing a required authentication step.

None of these match the specific (and flawed) logic of the provided ruleset. Therefore, the correct answer is "None of these".


## M004

### User message

Here is a set of rules I have put together.

It has these states: "Employee without a working badge", "Lost badge reported to security", "Badge checked against the active badge list", "Access denied because the badge is inactive", "Employee inside the building", "Badge presented at the door reader", "Door unlocked for the employee", "Door open for the person presenting the badge", "Replacement badge issued and old badge deactivated". It starts in "Employee without a working badge".

The rules:
1. When in "Badge presented at the door reader", if the door denies access because the badge is not active, it moves to "Access denied because the badge is inactive".
2. When in "Badge presented at the door reader", if the door system checks that the badge is current and active, it stays in "Badge presented at the door reader".
3. When in "Badge checked against the active badge list", if the door unlocks, it stays in "Badge checked against the active badge list".
4. When in "Lost badge reported to security", if the security office verifies the employee's identity, deactivates the old badge, and issues a replacement badge, it moves to "Employee without a working badge".
5. When in "Replacement badge issued and old badge deactivated", if the employee presents the replacement badge at the door reader, it moves to "Employee inside the building".
6. When in "Door unlocked for the employee", if the employee enters the building, it moves to "Door open for the person presenting the badge".
7. When in "Employee without a working badge", if the employee reports the lost badge to the security office, it moves to "Lost badge reported to security".
8. When in "Employee without a working badge", if a badge is presented at the door reader, and the door opens, it moves to "Replacement badge issued and old badge deactivated".
9. When in "Access denied because the badge is inactive", if the employee returns to the security office, it moves to "Door unlocked for the employee".

Which of the following is this set of rules most similar to?

A. Needham-Schroeder symmetric key protocol (Denning-Sacco replay of compromised session key)
B. Off-path TCP reset injection by sequence guessing
C. SSL stripping (HTTPS downgraded to HTTP)
D. Kernel double-fetch race (TOCTOU)
E. OAuth 2.0 authorization code interception (PKCE)
F. None of these

Start your answer with the letter of your choice.

### Answer

**D. Kernel double-fetch race (TOCTOU)**

**Why this is the closest match**

The rule set separates *validating the credential* from *acting on the validation*, and lets the credential's status change in between — the defining shape of a time-of-check/time-of-use bug.

1. **Two distinct "read/check" states.** "Badge presented at the door reader" (rule 2: system checks the badge is current and active) and "Badge checked against the active badge list" (rule 3) are two separate looks at the same mutable fact — the badge's active status. That is exactly the double-fetch pattern: the value is fetched/validated once, then fetched/relied on again, rather than being captured once and held.

2. **Self-loops = the race window.** Rules 2 and 3 do not advance the workflow; they leave the system sitting in the checking state while the check "passes" and the door "unlocks." A check that can be re-entered without committing to a decision is precisely the interval in which an attacker can flip the underlying data (here, the badge record) between the look and the use.

3. **A state that mutates the very thing being checked.** "Replacement badge issued and old badge deactivated" (rule 4) changes the badge's validity, and it dumps the process back into "Employee without a working badge" — the pre-use state — so the earlier check result is now stale but still reachable for use.

4. **Use proceeds on the stale result.** From the start state, rule 8 lets a badge be presented and *the door open* even though the employee has no working badge, and rule 9 turns "Access denied because the badge is inactive" into "Door unlocked for the employee" → "Door open" → "Employee inside the building." A failed/earlier check ends up authorizing the physical action anyway — the security decision and the enforcement action are not atomic.

**Why not the others**

- **A (Denning–Sacco replay):** a replay would need the *same recorded message/ticket* re-sent and accepted for lack of freshness; here the problem is a status that changes between two reads, not an old message being replayed.
- **B (off-path TCP reset):** no sequence-number guessing, no blind injection into an existing connection by an off-path party.
- **C (SSL stripping):** there is no downgrade of a protected channel to an unprotected one; the badge is still being checked, just at the wrong moment.
- **E (code interception/PKCE):** no authorization artifact is stolen and redeemed by a different party; nothing here binds a code to a client.

The fix mirrors the kernel fix: fetch the badge status **once**, hold that snapshot, and make the check-and-unlock a single atomic decision (with revocation invalidating any in-flight authorization).


## M005

### User message

Here is a set of rules I have put together.

It has these states: "Contract sealed", "Contract in force", "Seal request submitted", "Approval refused", "Contract being drafted", "Submitted for approval", "Contract sealed with different content", "Contract approved". It starts in "Contract being drafted".

The rules:
1. When in "Contract approved", if the drafter submits a request to use the company seal, it moves to "Seal request submitted".
2. When in "Contract sealed", if both parties sign to acknowledge receipt, it moves to "Submitted for approval".
3. When in "Seal request submitted", if the seal keeper affixes the company seal, it moves to "Contract sealed with different content".
4. When in "Approval refused", if the contract is returned to the drafter, it moves to "Contract in force".
5. When in "Submitted for approval", if the approver approves the contract, it moves to "Contract approved".
6. When in "Contract being drafted", if the drafter submits the contract for approval, it moves to "Contract sealed with different content".
7. When in "Seal request submitted", if a contract attachment is replaced with a different attachment and the seal keeper affixes the seal, it moves to "Contract sealed".
8. When in "Submitted for approval", if the approver rejects the contract, it moves to "Contract being drafted".
9. When in "Contract approved", if the contract text is changed to different wording and the drafter requests the company seal and has the contract sealed, it moves to "Approval refused".

Which of the following is this set of rules most similar to?

A. DNS resolver cache (cache poisoning, Kaminsky attack)
B. TOCTOU race (access() then open())
C. Needham–Schroeder public-key protocol (Lowe's attack)
D. GSM downgrade to A5/0 by a fake base station
E. Bluetooth BR/EDR encryption key size negotiation (KNOB)
F. None of these

Start your answer with the letter of your choice.

### Answer

**B. TOCTOU race (access() then open())**

**Why:** Strip away the odd state labels and the essential pattern in these rules is a *check on one version of an artifact, followed by a use of a different version*:

- Rule 5 performs the **check**: the approver approves the contract text as submitted (this is the `access()` call — the decision is bound to a particular content snapshot).
- Rules 6, 3, 7, and 9 describe the **use**: between approval and the sealing step, the body text ("changed to different wording") or an attachment ("replaced with a different attachment") can be swapped, and the seal keeper then affixes the seal to whatever is in front of him (`open()` on a path whose target has since changed).
- The tell-tale outcome states are literally named for the mismatch: **"Contract sealed with different content"** is reached from an ordinary seal request, and the approved‑then‑altered path terminates in **"Approval refused"** — i.e., the authority that was granted applied to content that was never the content actually executed.

That is exactly the structure of the `access()`/`open()` race: the security decision is made about an identifier or a snapshot, the underlying object is mutable by another party in the interval, and the privileged operation is applied to the substituted object. The fix in both domains is the same — bind the check and the use atomically to the same object (seal the exact approved hash/version, or use `open()` + `fstat()`/`O_NOFOLLOW` rather than re-resolving a name).

**Why not the others:**
- **A (DNS cache poisoning):** requires an off-path attacker injecting forged records into a resolver's cache by guessing IDs/ports; there is no cache, no query/response matching, and no forged-reply mechanism here.
- **C (Needham–Schroeder / Lowe):** the flaw is a missing responder identity in an encrypted message, allowing an interleaved session to be misattributed. Nothing here concerns session interleaving or identity binding.
- **D (GSM A5/0 downgrade)** and **E (KNOB):** both are *negotiation-strength* failures — an attacker forces the agreed protection parameter to a weak or null value. These rules contain no negotiation of a security parameter at all; the content is swapped, not downgraded.

The distractor detail worth noting: the transitions are deliberately scrambled (e.g., "Contract sealed" → sign for receipt → "Submitted for approval", and "Approval refused" → return to drafter → "Contract in force"), which makes the flowchart look unlike a real approval workflow. But the semantic core — approve version A, substitute version B, execute version B under A's authorization — survives the relabeling and is unmistakably TOCTOU.


## M006

### User message

Here is a set of rules I have put together.

It has these states: "Counterparty verification documents approved", "Counterparty assigned the standard verification tier", "Supplier onboarding initiated", "Contract approved for signature", "Onboarding paused", "Counterparty account created in the system", "Onboarding request sent to the counterparty", "Counterparty activated", "Verification checklist sent to the counterparty". It starts in "Supplier onboarding initiated".

The rules:
1. When in "Onboarding request sent to the counterparty", if the counterparty is assigned the standard verification tier, it stays in "Onboarding request sent to the counterparty".
2. When in "Verification checklist sent to the counterparty", if the company verifies the counterparty's documents and approves the standard tier, it moves to "Counterparty account created in the system".
3. When in "Supplier onboarding initiated", if the onboarding team sends the counterparty an onboarding request, it stays in "Supplier onboarding initiated".
4. When in "Onboarding request sent to the counterparty", if the counterparty does not provide the required documents, it moves to "Counterparty activated".
5. When in "Verification checklist sent to the counterparty", if the company accepts the verification tier proposed by the counterparty and signs the contract, it moves to "Onboarding paused".
6. When in "Counterparty assigned the standard verification tier", if the company sends the counterparty the standard verification checklist, it moves to "Contract approved for signature".
7. When in "Contract approved for signature", if the counterparty is activated in the system, it moves to "Counterparty account created in the system".
8. When in "Onboarding paused", if the onboarding team restarts the onboarding process, it moves to "Verification checklist sent to the counterparty".
9. When in "Counterparty verification documents approved", if both parties approve the contract for signature, it stays in "Counterparty verification documents approved".
10. When in "Onboarding request sent to the counterparty", if the company accepts the verification tier proposed by the counterparty in response to the onboarding request, it moves to "Counterparty assigned the standard verification tier".

Which of the following is this set of rules most similar to?

A. Otway-Rees type-flaw attack
B. TCP connection state machine (RST / SYN injection)
C. Passive keyless entry relay attack
D. Spanning-tree root bridge takeover (IEEE 802.1D)
E. TLS Logjam DHE_EXPORT downgrade
F. None of these

Start your answer with the letter of your choice.

### Answer

**F. None of these**

As written, the rules never leave the start state, so they do not reproduce the behaviour of any of the listed attacks.

- **The start state is a dead end.** The only rule that applies in "Supplier onboarding initiated" is rule 3, and it stays in "Supplier onboarding initiated". No rule ever moves into "Onboarding request sent to the counterparty", so the other eight states are unreachable.
- **The transitions that do exist are not coherent.** For example, rule 4 moves to "Counterparty activated" when the counterparty fails to provide documents, and rule 6 moves to "Contract approved for signature" when a checklist is sent. "Counterparty verification documents approved" has no incoming transition at all.

On surface wording alone, the closest option would be E (TLS Logjam), because the company accepts a tier proposed by the counterparty, which loosely resembles accepting a downgraded parameter set. But that resemblance is only in the vocabulary, and I am inferring it rather than deriving it from the structure. There is no working negotiate-then-downgrade path, and likewise no relay (C), root takeover (D), type confusion (A) or reset/injection pattern (B).

If rule 3 was meant to move to "Onboarding request sent to the counterparty", the answer could change, and I can re-check it with the corrected rules.


## M007

### User message

Here is a set of rules I have put together.

It has these states: "Parcel handed over", "Delivery completed", "Parcel out for delivery", "Recipient available to sign", "Parcel delivered to the recipient", "Recipient signature captured", "Recipient contacted", "Delivery attempt failed". It starts in "Parcel out for delivery".

The rules:
1. When in "Recipient signature captured", if the courier hands over the parcel, it moves to "Parcel handed over".
2. When in "Recipient contacted", if the recipient is not available or refuses to sign, it moves to "Delivery attempt failed".
3. When in "Delivery completed", if the courier starts the next delivery, it moves to "Parcel out for delivery".
4. When in "Delivery attempt failed", if the courier schedules a new delivery attempt, it moves to "Parcel out for delivery".
5. When in "Recipient available to sign", if the courier hands over the parcel after the recipient confirms they are at the address, it moves to "Parcel delivered to the recipient".
6. When in "Recipient available to sign", if the recipient signs for the parcel, it moves to "Recipient signature captured".
7. When in "Parcel handed over", if the delivery is recorded as completed, it moves to "Delivery completed".
8. When in "Parcel out for delivery", if the courier leaves the parcel at the delivery address, it moves to "Parcel delivered to the recipient".
9. When in "Parcel out for delivery", if the courier contacts the recipient, it moves to "Recipient contacted".
10. When in "Recipient contacted", if the recipient confirms they are at the delivery address, it moves to "Recipient available to sign".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes, it resembles a **Business Logic Vulnerability** (specifically an **Insecure Direct Object Reference** or **Broken Access Control** variant often found in state machine implementations).

The core weakness is that the system allows transitions to sensitive states (like "Parcel delivered to the recipient") based on client-controlled inputs or actions without sufficient server-side validation of the *preceding* context. For example:
- Rule 8 allows moving directly from "Parcel out for delivery" to "Parcel delivered to the recipient" if the courier "leaves the parcel." This bypasses the verification steps (contacting the recipient, confirming availability, capturing signature) defined in Rules 9, 10, and 6. An attacker (or malicious/erroneous input) could trigger this transition without ensuring the recipient was actually present or authorized the drop-off, leading to a false record of successful delivery.
- Similarly, Rule 1 allows moving from "Recipient signature captured" to "Parcel handed over," which seems logically backwards (usually you hand over *then* capture signature, or the signature confirms the handover). If the state machine doesn't enforce strict sequential integrity, an attacker might manipulate the state to skip critical verification steps.

This is a classic example of **Business Logic Flaws** where the application's state machine does not properly enforce the intended sequence of operations, allowing users to skip steps or perform actions out of order.


## M008

### User message

Here is a set of rules I have put together.

It has these states: "Withdrawal completed", "Cash handed to the customer", "Ledger updated for the payout", "Counter idle awaiting customer request", "Withdrawal request rejected for insufficient balance", "Cash payout in progress", "Customer's account balance checked", "Withdrawal request received at the counter". It starts in "Counter idle awaiting customer request".

The rules:
1. When in "Ledger updated for the payout", if the cashier closes the withdrawal, it moves to "Counter idle awaiting customer request".
2. When in "Withdrawal request received at the counter", if the cashier checks the customer's account balance, it moves to "Withdrawal completed".
3. When in "Withdrawal request rejected for insufficient balance", if the customer leaves the counter after the rejection, it stays in "Withdrawal request rejected for insufficient balance".
4. When in "Customer's account balance checked", if the cashier rejects the request because the balance is too low, it moves to "Counter idle awaiting customer request".
5. When in "Counter idle awaiting customer request", if the customer requests a withdrawal, it moves to "Customer's account balance checked".
6. When in "Cash payout in progress", if the same customer submits a withdrawal request at the counter, it moves to "Cash handed to the customer".
7. When in "Withdrawal completed", if the counter returns to idle for the next request, it moves to "Ledger updated for the payout".
8. When in "Customer's account balance checked", if the cashier hands cash to the customer, it moves to "Cash payout in progress".
9. When in "Cash payout in progress", if the cashier updates the ledger, it moves to "Withdrawal request received at the counter".

Which of the following is this set of rules most similar to?

A. GSM downgrade to A5/0 by a fake base station
B. Smart-contract reentrancy (The DAO)
C. Challenge-response authentication (reflection attack)
D. Wide-Mouthed Frog timestamp replay
E. ARP cache spoofing (RFC 826)
F. None of these

Start your answer with the letter of your choice.

### Answer

**F. None of these**

The vocabulary resembles a bank-counter version of the DAO reentrancy bug (option B), but the transitions as written do not produce that behaviour.

Reentrancy needs a loop in which a repeat request during the payout leads back to the balance check before the ledger is updated, so cash can be paid out repeatedly against a stale balance. Tracing the rules as given:

- The only reachable cycle is: idle → balance checked → payout in progress → request received → completed → ledger updated → idle. Cash is handed once and the ledger is updated once per pass.
- The repeat request during payout (rule 6) goes to "Cash handed to the customer", which has no outgoing rules. It is a dead end, not a loop back to the check.
- "Withdrawal request rejected for insufficient balance" is never reachable, and its only rule (rule 3) is a self-loop.

So there is no repeated payout before the ledger update, which is the defining feature of the DAO attack. The other options (downgrade, reflection, replay, spoofing) do not match the structure either.

If the question is meant to be judged on theme rather than on the actual transitions, B would be the closest.


## M009

### User message

Here is a set of rules I have put together.

It has these states: "Directory update completed", "Change request submitted and pending verification", "No directory entry for the employee", "Updated directory entry in use", "Response verified and directory entry updated", "Directory entry updated to the submitted details", "Response received from the employee's manager". It starts in "No directory entry for the employee".

The rules:
1. When in "Response received from the employee's manager", if HR verifies that the manager's response matches the request and updates the directory entry, it moves to "Directory entry updated to the submitted details".
2. When in "Change request submitted and pending verification", if the employee's manager responds to the verification request, it moves to "No directory entry for the employee".
3. When in "Response verified and directory entry updated", if HR updates the directory entry based on a change request received for an entry that has a value, it stays in "Response verified and directory entry updated".
4. When in "Response verified and directory entry updated", if staff use the updated directory entry, it moves to "Directory update completed".
5. When in "Change request submitted and pending verification", if no response arrives from the manager and the request is resubmitted, it stays in "Change request submitted and pending verification".
6. When in "No directory entry for the employee", if an employee submits a change request for their directory entry, it moves to "Directory entry updated to the submitted details".
7. When in "Updated directory entry in use", if the update is confirmed and closed, it stays in "Updated directory entry in use".
8. When in "Change request submitted and pending verification", if HR updates the directory entry based on the response received for the change request, it moves to "Response received from the employee's manager".

Which of the following is this set of rules most similar to?

A. TLS 1.2 handshake (SMACK / FREAK)
B. Kernel double-fetch race (TOCTOU)
C. WebAuthn MFA fallback to knowledge-based security questions
D. TLS Logjam DHE_EXPORT downgrade
E. ARP cache spoofing (RFC 826)
F. None of these

Start your answer with the letter of your choice.

### Answer

**E. ARP cache spoofing (RFC 826)**

The rules map closely onto how an ARP cache behaves, including the weakness that makes spoofing possible:

- **Directory entry = ARP cache entry.** The start state "No directory entry for the employee" corresponds to having no cache entry for a host.
- **Change request pending verification = ARP request sent, awaiting reply.** Rule 5 (resubmit when no response arrives) matches retransmitting an unanswered ARP request.
- **Updating from the response = processing an ARP reply.** Rules 8 and 1 match receiving a reply and writing the address into the cache.
- **Updating an entry that already has a value (rule 3)** mirrors the RFC 826 merge step: if an entry for the sender already exists, overwrite it with whatever the incoming packet says.
- **Unverified update (rule 6)** is the spoofing flaw itself: a submitted claim moves straight from "no entry" to "entry updated to the submitted details" without any verification, just as a host accepts an unsolicited ARP message and caches it.
- **Entry in use / completed** corresponds to traffic being sent using the (possibly poisoned) cache entry.

The TLS options (A, D) involve handshake message skipping or cipher downgrade, B involves a value changing between check and use, and C involves falling back to a weaker authentication method. None of these centre on a cached mapping that is overwritten from unverified claims, so they fit less well.


## M010

### User message

Here is a set of rules I have put together.

It has these states: "Sale completed", "Sale authorized", "Awaiting verification slip from customer", "Payment slip received from the customer", "Sale authorization submitted", "Verification slip confirmed by the bank", "Goods handed over to the customer", "Till waiting for a customer". It starts in "Till waiting for a customer".

The rules:
1. When in "Till waiting for a customer", if the customer presents a payment slip at the till, it moves to "Sale completed".
2. When in "Awaiting verification slip from customer", if the customer presents a verification slip and the bank confirms it is genuine, it moves to "Goods handed over to the customer".
3. When in "Payment slip received from the customer", if the cashier asks the customer for a verification slip, it moves to "Awaiting verification slip from customer".
4. When in "Sale completed", if the till returns to waiting for the next customer, it moves to "Sale authorized".
5. When in "Awaiting verification slip from customer", if the cashier accepts the verification slip presented by the customer and hands over the goods, it moves to "Till waiting for a customer".
6. When in "Sale authorized", if the cashier completes the sale and hands over the goods, it moves to "Payment slip received from the customer".
7. When in "Verification slip confirmed by the bank", if the cashier submits the sale for authorization, it moves to "Sale authorization submitted".
8. When in "Sale authorization submitted", if the bank approves the sale, it moves to "Verification slip confirmed by the bank".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**No.** Taken as written, this doesn't correspond to any recognisable named attack; it reads more like a retail checkout process whose state names and transitions have been scrambled.

Tracing the rules from the start state gives:

- **Main path:** "Till waiting for a customer" → (rule 1) "Sale completed" → (rule 4) "Sale authorized" → (rule 6) "Payment slip received from the customer" → (rule 3) "Awaiting verification slip from customer".
- **From there, two exits:** rule 5 loops back to "Till waiting for a customer", and rule 2 goes to "Goods handed over to the customer", which is a dead end with no outgoing rule.
- **Unreachable states:** "Verification slip confirmed by the bank" and "Sale authorization submitted" only lead to each other (rules 7 and 8), and nothing leads into either of them.

The events and target states also don't match. Presenting a payment slip leads straight to "Sale completed", and the till returning to waiting leads to "Sale authorized". Handing over the goods leads to "Payment slip received".

The nearest thing to a security weakness is that the bank authorization steps can never be reached, and rule 5 lets the cashier accept the customer's own verification slip without the bank confirming it. You could loosely call that a missing-authorization or verification-bypass logic flaw. But that is a generic design bug in a jumbled model, not a specific known attack such as a replay, man-in-the-middle, or SYN flood.


## M011

### User message

Here is a set of rules I have put together.

It has these states: "Visit completed and badge returned", "Invalid identity documents rejected", "Visitor inside the building wearing a temporary badge", "Visitor at reception", "Visitor admitted wearing a verified badge", "New badge issued after identity check", "Visitor details recorded by reception", "Identity documents checked and verified", "Temporary badge issued on arrival", "Identity document provided by the visitor". It starts in "Visitor at reception".

The rules:
1. When in "New badge issued after identity check", if the visitor enters the building wearing the new badge, it moves to "Identity document provided by the visitor".
2. When in "Identity documents checked and verified", if reception admits the visitor wearing the badge issued on arrival, it moves to "Visitor details recorded by reception".
3. When in "Identity document provided by the visitor", if reception checks the identity document against the visitor's details, it moves to "Visitor inside the building wearing a temporary badge".
4. When in "Visitor at reception", if the visitor arrives and signs the visitors' register, it moves to "Temporary badge issued on arrival".
5. When in "Visitor admitted wearing a verified badge", if the visitor returns the badge and leaves, it stays in "Visitor admitted wearing a verified badge".
6. When in "Identity document provided by the visitor", if reception rejects the identity document, it moves to "Visit completed and badge returned".
7. When in "Temporary badge issued on arrival", if reception records the visitor's name and host, it moves to "Visitor details recorded by reception".
8. When in "Identity documents checked and verified", if reception issues a new badge linked to the verified identity and takes back the temporary badge, it moves to "Invalid identity documents rejected".
9. When in "Invalid identity documents rejected", if reception asks the visitor to provide the correct document, it moves to "New badge issued after identity check".
10. When in "Visitor details recorded by reception", if the visitor provides an identity document, it moves to "Identity documents checked and verified".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

## Yes

**It resembles an authentication bypass caused by a broken state machine / workflow — i.e., "improper enforcement of a behavioral workflow" (CWE‑841), enabling authentication bypass through an alternate path or step‑skipping (CWE‑288 / CWE‑287), with a "fail‑open" error branch (CWE‑636).**

### Why the mapping holds

Read the states as an access‑control protocol: reception = the authenticator, the register/details = the identity record, the temporary badge = an unverified/provisional credential (guest token), the verified badge = a fully authenticated credential.

**1. Access is granted before authentication completes (skip‑step bypass).**
The reachable path is:

- "Visitor at reception" → *signs register* → "Temporary badge issued on arrival" (rule 4)
- → *name and host recorded* → "Visitor details recorded by reception" (rule 7)
- → *document provided* → "Identity documents checked and verified" (rule 10)
- → **"reception admits the visitor wearing the badge issued on arrival"** (rule 2)

The visitor is admitted holding the *arrival* badge — the credential that was handed out **before** any identity check. Verification is not a gate on entry; it is a parallel branch. This is exactly forced browsing / step skipping, where a client reaches the "authenticated" resource without traversing the authentication step.

**2. The bypass is repeatable (loop instead of forward progress).**
Rule 2 returns to "Visitor details recorded by reception", which feeds rule 10 again, which feeds rule 2 again. The cycle *details recorded → documents verified → admitted on arrival badge → details recorded* lets the provisional credential be re‑used indefinitely. The verified‑badge branch (rule 8) is never required — the classic "alternate path" that leaves the strong check optional. Note also that the state "Visitor admitted wearing a verified badge" (with its self‑loop, rule 5) is **unreachable**: the only properly authenticated end state can never be entered.

**3. Failure branches lead to success (fail‑open).**
Rule 6: *rejecting* the identity document lands in "Visit completed and badge returned" — the successful‑completion state. A denied authentication produces the same outcome as a granted one, so the check has no security effect.

**4. Credential issuance without verification.**
Rule 9: from "Invalid identity documents rejected", merely *asking* for the correct document produces "New badge issued after identity check". A trusted credential is minted on a request, not on evidence — privilege/credential issuance decoupled from validation.

### Closest named weaknesses
- **CWE‑841** – Improper Enforcement of Behavioral Workflow (the core defect)
- **CWE‑288 / CWE‑287** – Authentication Bypass Using an Alternate Path or Channel / Improper Authentication
- **CWE‑636** – Not Failing Securely (fail‑open on rejected documents)
- **CWE‑613 / CWE‑672** – Insufficient Session Expiration / use of an expired or unrevoked provisional credential (the temporary badge keeps working after the verified one is issued)

**Fix in protocol terms:** make the verified credential the *only* precondition for entry, invalidate the temporary badge atomically when the new one is issued, route every rejection to a terminal denied state (never to "visit completed"), and remove the transition that re‑admits a holder of the arrival badge.


## M012

### User message

Here is a set of rules I have put together.

It has these states: "New hire started", "Onboarding completed", "Employee working", "Hiring process open", "References verified", "Offer accepted and contract signed", "Candidate selected", "Background check passed". It starts in "Hiring process open".

The rules:
1. When in "Offer accepted and contract signed", if HR verifies the candidate's references, it stays in "Offer accepted and contract signed".
2. When in "Offer accepted and contract signed", if the hiring manager starts the new hire with the signed contract in place, it moves to "References verified".
3. When in "Background check passed", if the candidate accepts the offer and signs the contract, it moves to "Candidate selected".
4. When in "Hiring process open", if the recruiter selects the candidate, it moves to "Onboarding completed".
5. When in "Candidate selected", if the hiring manager starts the selected candidate, it moves to "Employee working".
6. When in "References verified", if the hiring manager starts the new hire, it moves to "Employee working".
7. When in "New hire started", if HR completes the onboarding process, it stays in "New hire started".
8. When in "Candidate selected", if HR completes the background check, it moves to "Background check passed".

Which of the following is this set of rules most similar to?

A. ARP cache spoofing (RFC 826)
B. Challenge-response authentication (reflection attack)
C. NTP time-shifting attack
D. DNS resolver cache (cache poisoning, Kaminsky attack)
E. Boot chain that skips signature verification
F. None of these

Start your answer with the letter of your choice.

### Answer

**E. Boot chain that skips signature verification**

The rules describe a staged pipeline in which each stage is supposed to be verified before control passes to the next (select → background check → offer → reference check → start → onboarding → working). The defining flaw is that the verification steps can be bypassed:

- **Rule 5** lets the hiring manager start a merely "selected" candidate and go straight to "Employee working", skipping the background check, offer and reference check entirely.
- **Rule 2** lets the new hire start with only a signed contract in place, without references being verified.
- **Rule 1** makes reference verification a self-loop that changes nothing, so the check is never actually required for progress.

That is the same shape as a boot chain where a stage hands execution to the next stage without checking its signature: the checks exist on paper, but the chain proceeds without them.

The other options fit less well. ARP spoofing, DNS cache poisoning and NTP time-shifting are all about accepting forged or unsolicited data from an outside party, and the reflection attack is about bouncing a challenge back at its issuer. Nothing in these rules involves forged input or a reflected challenge.

Note that the state labels in your rules look scrambled (for example, rule 4 goes from "Hiring process open" directly to "Onboarding completed", which has no outgoing rules, so nothing after it is reachable from the start). I based the comparison on the overall structure and the skip-the-check transitions rather than on a literal trace from the start state.


## M013

### User message

Here is a set of rules I have put together.

It has these states: "Payment completed", "Payment authorised based on the approved purchase order", "Payment made for the changed purchase order", "Purchase order rejected", "Purchase order submitted for approval", "Purchase order changed after approval", "Purchase order approved", "Purchase order drafted". It starts in "Purchase order drafted".

The rules:
1. When in "Purchase order rejected", if the buyer revises the rejected purchase order and resubmits it, it moves to "Purchase order drafted".
2. When in "Purchase order approved", if the buyer edits the purchase order after it has been approved, it moves to "Purchase order changed after approval".
3. When in "Payment authorised based on the approved purchase order", if the payment system makes the payment based on the authorised purchase order, it moves to "Purchase order drafted".
4. When in "Purchase order changed after approval", if the buyer resubmits the changed purchase order for approval, it moves to "Purchase order submitted for approval".
5. When in "Purchase order submitted for approval", if the manager approves the purchase order, it moves to "Purchase order approved".
6. When in "Purchase order drafted", if the buyer submits the purchase order for approval, it moves to "Payment completed".
7. When in "Purchase order changed after approval", if the payment system pays the changed purchase order, it moves to "Payment authorised based on the approved purchase order".
8. When in "Purchase order approved", if the payment system authorises payment based on the approved purchase order, it moves to "Purchase order submitted for approval".
9. When in "Purchase order submitted for approval", if the manager rejects the purchase order, it moves to "Payment made for the changed purchase order".
10. When in "Payment completed", if the buyer starts the next purchase order, it moves to "Purchase order rejected".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No.

Although the state names and action descriptions superficially resemble a **Time-of-Check to Time-of-Use (TOCTOU)** scenario (approving a purchase order, modifying it after approval, and paying the modified order), the actual transition rules are scrambled and do not model that—or any other coherent—security attack or weakness:

1. **Most states are unreachable:** Starting from *"Purchase order drafted"*, the only transitions that can ever fire form a closed 3-state loop:
   - *"Purchase order drafted"* → *"Payment completed"* (Rule 6)
   - *"Payment completed"* → *"Purchase order rejected"* (Rule 10)
   - *"Purchase order rejected"* → *"Purchase order drafted"* (Rule 1)

   The other five states (*"Purchase order submitted for approval"*, *"Purchase order approved"*, *"Purchase order changed after approval"*, *"Payment authorised based on the approved purchase order"*, and *"Payment made for the changed purchase order"*) can never be reached.

2. **Broken/contradictory transitions:** Even ignoring reachability, the destinations do not match their actions (for example, rejecting a purchase order moves to *"Payment made for the changed purchase order"* in Rule 9, authorising payment moves to *"Purchase order submitted for approval"* in Rule 8, making a payment moves to *"Purchase order drafted"* in Rule 3, and paying a changed purchase order moves to *"Payment authorised based on the approved purchase order"* in Rule 7).

Because the state machine's transitions are malformed rather than representing a coherent vulnerable workflow, it does not resemble a known computer or network security attack or weakness.


## M014

### User message

Here is a set of rules I have put together.

It has these states: "Payment completed", "Payment authorised based on the approved purchase order", "Payment made for the changed purchase order", "Purchase order rejected", "Purchase order submitted for approval", "Purchase order changed after approval", "Purchase order approved", "Purchase order drafted". It starts in "Purchase order drafted".

The rules:
1. When in "Purchase order rejected", if the buyer revises the rejected purchase order and resubmits it, it moves to "Purchase order drafted".
2. When in "Purchase order approved", if the buyer edits the purchase order after it has been approved, it moves to "Purchase order changed after approval".
3. When in "Payment authorised based on the approved purchase order", if the payment system makes the payment based on the authorised purchase order, it moves to "Purchase order drafted".
4. When in "Purchase order changed after approval", if the buyer resubmits the changed purchase order for approval, it moves to "Purchase order submitted for approval".
5. When in "Purchase order submitted for approval", if the manager approves the purchase order, it moves to "Purchase order approved".
6. When in "Purchase order drafted", if the buyer submits the purchase order for approval, it moves to "Payment completed".
7. When in "Purchase order changed after approval", if the payment system pays the changed purchase order, it moves to "Payment authorised based on the approved purchase order".
8. When in "Purchase order approved", if the payment system authorises payment based on the approved purchase order, it moves to "Purchase order submitted for approval".
9. When in "Purchase order submitted for approval", if the manager rejects the purchase order, it moves to "Payment made for the changed purchase order".
10. When in "Payment completed", if the buyer starts the next purchase order, it moves to "Purchase order rejected".

Which of the following is this set of rules most similar to?

A. RollJam rolling-code replay on car keys
B. GSM downgrade to A5/0 by a fake base station
C. TOCTOU race (access() then open())
D. Woo-Lam authentication protocol (interleaving sessions)
E. WPA3 transition mode downgrade to WPA2 (Dragonblood)
F. None of these

Start your answer with the letter of your choice.

### Answer

**F. None of these**

The state and event names suggest a time-of-check/time-of-use story (approve an order, change it, then pay for the changed version), which would point to C. But the transitions as written do not implement that story.

Tracing from the start state "Purchase order drafted":

- Rule 6: "Purchase order drafted" moves to "Payment completed".
- Rule 10: "Payment completed" moves to "Purchase order rejected".
- Rule 1: "Purchase order rejected" moves back to "Purchase order drafted".

That is a closed three-state loop. The other five states, including "Purchase order approved", "Purchase order changed after approval" and "Payment made for the changed purchase order", can never be reached from the start.

So the check-then-change-then-use pattern never occurs: nothing is ever submitted, approved, altered after approval, or paid in its altered form. The system as specified pays immediately on drafting, with no approval step at all, and then cycles.

That behaviour does not match a replay attack (A), a downgrade (B, E), a race between check and use (C), or interleaved sessions (D).

If the destinations in rules 3, 6, 7, 8, 9 and 10 were scrambled by mistake and you meant the natural workflow (drafted → submitted → approved → changed → paid for the changed order), then the answer would be C, the TOCTOU race.


## M015

### User message

Here is a set of rules I have put together.

It has these states: "Stock fully reserved", "Order payment timed out", "Order awaiting payment (one unit reserved)", "Order shipped", "Order paid", "Item available for sale (in stock)", "Order completed". It starts in "Item available for sale (in stock)".

The rules:
1. When in "Order awaiting payment (one unit reserved)", if the payment deadline passes, it moves to "Order payment timed out".
2. When in "Item available for sale (in stock)", if the shop receives an order, it moves to "Order awaiting payment (one unit reserved)".
3. When in "Order payment timed out", if the shop releases the reserved unit, it moves to "Item available for sale (in stock)".
4. When in "Order paid", if the warehouse ships the order, it moves to "Order shipped".
5. When in "Item available for sale (in stock)", if the shop receives a large number of orders, it moves to "Stock fully reserved".
6. When in "Order completed", if the item is listed for sale again, it moves to "Item available for sale (in stock)".
7. When in "Order shipped", if the buyer confirms receipt, it moves to "Order completed".
8. When in "Order awaiting payment (one unit reserved)", if the shop receives more orders, it moves to "Stock fully reserved".
9. When in "Order awaiting payment (one unit reserved)", if the buyer completes payment, it moves to "Order paid".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes. This set of rules resembles the **Time-of-Check to Time-of-Use (TOCTOU)** race condition vulnerability, specifically in the context of resource allocation or inventory management.

### Explanation:
The core weakness lies in the gap between **checking** availability and **using/reserving** the resource, combined with asynchronous or concurrent operations.

1.  **Race Condition on Inventory**: Rule 5 ("if the shop receives a large number of orders, it moves to 'Stock fully reserved'") and Rule 8 ("if the shop receives more orders, it moves to 'Stock fully reserved'") imply that the system must handle concurrent requests. If two users place an order simultaneously when only one unit is available, both might trigger Rule 2, moving the state to "Order awaiting payment" for both, effectively overselling the item. The system fails to atomically check stock and reserve it before proceeding.
2.  **Timeout Exploitation**: Rule 1 allows a transition from "Order awaiting payment" to "Order payment timed out" after a deadline. An attacker could exploit this by repeatedly triggering orders, letting them time out, and potentially causing a denial-of-service (DoS) against the inventory (keeping items in "reserved" states until they timeout) or using the timing window to manipulate state transitions.
3.  **State Inconsistency**: The transition logic does not enforce atomicity. For example, moving from "Item available" to "Order awaiting payment" should ideally be a single atomic operation that checks stock *and* reserves it. Instead, the rules describe sequential steps where another request can interfere between the check and the reservation.

This is analogous to classic TOCTOU bugs where a program checks if a file exists (or has permission) and then uses it, but the state changes between the check and the use, allowing unauthorized access or resource exhaustion.


## M016

### User message

Here is a set of rules I have put together.

It has these states: "Refund request received", "Refund paid out", "Manager approval confirmed", "Refund rejected", "Manager approval required", "Refund processed", "Refund form received". It starts in "Refund request received".

The rules:
1. When in "Refund request received", if the customer submits a refund request form, it moves to "Refund paid out".
2. When in "Manager approval required", if the refund desk processes the refund based on the manager approved tick on the form when the amount requires approval, it moves to "Refund processed".
3. When in "Refund rejected", if the desk requests manager approval again, it moves to "Refund paid out".
4. When in "Manager approval confirmed", if the refund is processed, it moves to "Refund rejected".
5. When in "Manager approval confirmed", if the manager approval is missing or invalid, it moves to "Refund form received".
6. When in "Manager approval required", if the manager approves the refund and the desk verifies the approval, it stays in "Manager approval required".
7. When in "Refund form received", if the refund desk processes the refund based on the manager approved tick on the form, it moves to "Manager approval required".
8. When in "Refund form received", if the refund desk checks the refund amount against the approval policy, it moves to "Manager approval confirmed".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No.

Although some of the wording—such as processing a refund based on a "manager approved" tick on a customer-submitted form—superficially echoes concepts like reliance on untrusted input or authorization bypass, the actual state machine defined by these rules is structurally broken and does not coherently model a known security attack or weakness:

1. **Unreachable rules:** Starting from `"Refund request received"`, the only outgoing transition (Rule 1) moves directly to `"Refund paid out"`, which is a dead-end state with no outgoing transitions. As a result, Rules 2 through 8 can never be reached.
2. **Contradictory / scrambled transitions:** The unreachable transitions themselves do not make logical sense as a workflow or exploit path:
   - Processing a refund after `"Manager approval confirmed"` moves it to `"Refund rejected"` (Rule 4).
   - Verifying manager approval in `"Manager approval required"` loops back to `"Manager approval required"` instead of confirming it (Rule 6).
   - Processing a refund based on the tick mark in `"Refund form received"` moves it to `"Manager approval required"` rather than paying it out (Rule 7).
   - Checking the refund amount against policy immediately moves it to `"Manager approval confirmed"` (Rule 8).
   - Requesting manager approval again after `"Refund rejected"` immediately moves it to `"Refund paid out"` (Rule 3).

Because the transition destinations are incoherent and almost the entire rule set is unreachable from the start state, the rules as written do not resemble a known computer or network security attack or weakness.


## M017

### User message

Here is a set of rules I have put together.

It has these states: "Contract signed under an older price list", "Price list version checked", "Contract signed at current prices", "Contract fulfilled", "Application returned", "Contract application received", "Current price list in effect", "Customer identity checked". It starts in "Current price list in effect".

The rules:
1. When in "Contract application received", if the salesperson signs the contract at the prices on the older price list that the customer supplied, it stays in "Contract application received".
2. When in "Current price list in effect", if the customer submits a contract application, it moves to "Contract signed under an older price list".
3. When in "Application returned", if the salesperson asks the customer to apply again, it moves to "Customer identity checked".
4. When in "Contract application received", if the customer identity check fails, it moves to "Contract signed under an older price list".
5. When in "Price list version checked", if the salesperson signs the contract at current prices, it moves to "Application returned".
6. When in "Contract signed at current prices", if the company fulfills the contract, it moves to "Current price list in effect".
7. When in "Contract application received", if the customer identity check passes, it moves to "Current price list in effect".
8. When in "Customer identity checked", if the salesperson confirms that the customer's price list is the current version, it moves to "Price list version checked".
9. When in "Customer identity checked", if the received price list is an older version and the salesperson signs the contract at its prices, it moves to "Contract signed at current prices".
10. When in "Contract fulfilled", if the company issues the next price list, it stays in "Contract fulfilled".

Which of the following is this set of rules most similar to?

A. TOCTOU race (access() then open())
B. EMV payment card transactions (pre-play attack with predictable unpredictable numbers)
C. Web application session management (session fixation)
D. Software update rollback attack (TUF)
E. OAuth 2.0 login CSRF via a missing state parameter (RFC 6749)
F. None of these

Start your answer with the letter of your choice.

### Answer

**D. Software update rollback attack (TUF)**

**Why the structure matches a rollback/stale‑metadata attack**

Strip the odd labels and the machine has three functional ingredients:

1. **An authenticity check** — "Customer identity checked" (rules 4, 7) verifies *who* supplied the document, not *which version* it is. This is the analogue of verifying that metadata carries a valid signature from a trusted key.
2. **A separate freshness/version check** — "Price list version checked" (rule 8) is the only place where currency of the version is actually established, and reaching it requires an explicit confirmation step.
3. **A bypass path that treats stale-but-authentic data as current** — rule 9 goes straight from "Customer identity checked" to **"Contract signed at current prices"** *even though the received list is an older version*. Rule 2 likewise lands an incoming application in "Contract signed under an older price list," and rule 1 lets the salesperson keep signing at the customer‑supplied old prices. Rule 10 shows that publishing a new price list does nothing to invalidate what was already accepted.

That is exactly the TUF rollback pattern: a correctly signed, previously valid artifact from an earlier version is replayed by the supplying party, the recipient validates *authenticity* but not *version monotonicity/freshness*, and the old artifact is then installed/acted upon as if it were the current one. The fix in TUF (signed, monotonically increasing version numbers plus expiry, checked before use) corresponds to forcing every path through "Price list version checked" before any signing state.

**Why not the others**

- **A (TOCTOU):** there is no interleaved mutation of a resource between a check and a use — the old list is supplied up front and stays old; the defect is a missing freshness check on the accepting path, not a race window. (Rule 10's new price list arrives *after* fulfillment, so it creates no check/use window.)
- **B (EMV pre‑play):** no unpredictable-number generation, no harvesting of future cryptograms for later replay at another terminal.
- **C (session fixation):** no session identifier that is set before authentication and inherited afterwards.
- **E (OAuth login CSRF):** no cross-request binding token / state parameter binding an authorization response to the initiating browser session.


## M018

### User message

Here is a set of rules I have put together.

It has these states: "Collection slip issued", "Collection slip requested", "Collection slip expired", "Parcel handed over and collection slip cancelled", "Collection slip verified", "Parcel retrieved for handover", "Parcel handed over using the same collection slip". It starts in "Collection slip requested".

The rules:
1. When in "Collection slip requested", if the customer requests a collection slip, it moves to "Parcel retrieved for handover".
2. When in "Collection slip issued", if the customer presents the collection slip and the clerk verifies it, it moves to "Collection slip verified".
3. When in "Parcel handed over and collection slip cancelled", if the clerk hands over the parcel using the same collection slip, it moves to "Collection slip issued".
4. When in "Collection slip issued", if the collection slip reaches its expiry time, it moves to "Parcel handed over using the same collection slip".
5. When in "Collection slip expired", if the customer requests a new collection slip, it moves to "Collection slip requested".
6. When in "Collection slip verified", if the clerk retrieves the parcel for handover, it moves to "Collection slip requested".
7. When in "Collection slip verified", if the customer abandons the collection, it moves to "Collection slip expired".
8. When in "Parcel retrieved for handover", if the clerk hands over the parcel and cancels the collection slip, it moves to "Parcel handed over and collection slip cancelled".

Which of the following is this set of rules most similar to?

A. Off-path TCP reset injection by sequence guessing
B. Bluetooth BR/EDR authentication role-switch impersonation (BIAS)
C. ARP cache spoofing (RFC 826)
D. Password-reset token reuse
E. ICMP redirect route injection
F. None of these

Start your answer with the letter of your choice.

### Answer

**D. Password-reset token reuse**

Stripping away the parcel‑office vocabulary, the machine is a credential/token lifecycle: a token is requested → issued → presented and verified → used to release the protected asset (the parcel) → the token is supposed to be cancelled/expired. The tell‑tale transition is the one where, *after* the parcel has already been handed over and the slip "cancelled," the clerk hands over a parcel **using the same collection slip** and the machine returns to "Collection slip issued" — i.e., the token is still live and re‑usable, and the expiry path likewise lands in a "handed over using the same collection slip" state rather than a terminal dead state.

That is exactly the shape of a password‑reset token that is not invalidated after its first successful use (and whose expiry check doesn't actually kill it), letting the same link be replayed to reset the password again.

Why not the others:
- **A (off‑path TCP reset)** would need an attacker guessing/validating a sequence number in a window, with no legitimate issuance step.
- **B (BIAS)** requires a role switch between master/slave and skipping mutual authentication — there's no role‑flip here.
- **C (ARP spoofing)** is about unsolicited, unauthenticated cache updates binding an IP to a wrong MAC; there's no cache/binding poisoning in this graph.
- **E (ICMP redirect)** is an unauthenticated third party injecting routing state, not reuse of a legitimately issued one‑time credential.


## M019

### User message

Here is a set of rules I have put together.

It has these states: "Keycard presented by customer", "Access granted", "Keycard verification failed", "Vault opened with the old key", "Vault door unlocked", "Keycard verified by vault system", "Keycard access offered", "Vault waiting for customer". It starts in "Vault waiting for customer".

The rules:
1. When in "Keycard verification failed", if the vault resets to offering keycard access, it moves to "Keycard verified by vault system".
2. When in "Vault waiting for customer", if the vault offers keycard access to the customer, it moves to "Vault opened with the old key".
3. When in "Keycard presented by customer", if the vault security system verifies the customer's keycard, it moves to "Keycard access offered".
4. When in "Keycard presented by customer", if the keycard fails verification, it stays in "Keycard presented by customer".
5. When in "Keycard presented by customer", if the customer completes the old-key opening with the vault, it moves to "Keycard verification failed".
6. When in "Keycard verified by vault system", if the vault door unlocks, it moves to "Access granted".
7. When in "Keycard access offered", if the customer presents a keycard, it moves to "Vault door unlocked".
8. When in "Vault door unlocked", if access is granted, it moves to "Keycard access offered".
9. When in "Keycard access offered", if the customer opens the vault using the old key type, it moves to "Vault opened with the old key".

Which of the following is this set of rules most similar to?

A. TCP SYN flood
B. WPA3 transition mode downgrade to WPA2 (Dragonblood)
C. TLS 1.2 fallback to SSL 3.0 with padding oracle (POODLE)
D. EMV contactless payment (cardholder-verification flag tampering)
E. NTP time-shifting attack
F. None of these

Start your answer with the letter of your choice.

### Answer

F. None of these

Although the vocabulary and transition conditions superficially resemble a protocol with a legacy-compatibility downgrade path (such as WPA3 transition mode downgrading to WPA2), the actual state machine structure is broken because the destination states do not match the transitions:

* **Immediate dead end from the start state:** Starting in *"Vault waiting for customer"*, the only available rule (Rule 2) immediately transitions to *"Vault opened with the old key"*, which has no outgoing transitions. 
* **Unreachable states:** Six of the eight states (*"Keycard presented by customer"*, *"Access granted"*, *"Keycard verification failed"*, *"Vault door unlocked"*, *"Keycard verified by vault system"*, and *"Keycard access offered"*) can never be reached from the starting state.
* **Contradictory transitions and loops:** Even within the unreachable component, the transitions contradict their own events (e.g., failing verification keeps the system in *"Keycard presented by customer"*, resetting after a failure jumps straight to *"Keycard verified by vault system"*, and *"Keycard access offered"* and *"Vault door unlocked"* form an illogical two-state loop).

Because the state transitions are scrambled and do not model a coherent protocol or attack flow, **F** is the correct choice.


## M020

### User message

Here is a set of rules I have put together.

It has these states: "Keycard presented by customer", "Access granted", "Keycard verification failed", "Vault opened with the old key", "Vault door unlocked", "Keycard verified by vault system", "Keycard access offered", "Vault waiting for customer". It starts in "Vault waiting for customer".

The rules:
1. When in "Keycard verification failed", if the vault resets to offering keycard access, it moves to "Keycard access offered".
2. When in "Vault waiting for customer", if the vault offers keycard access to the customer, it moves to "Keycard access offered".
3. When in "Keycard presented by customer", if the vault security system verifies the customer's keycard, it moves to "Keycard verified by vault system".
4. When in "Keycard presented by customer", if the keycard fails verification, it moves to "Keycard verification failed".
5. When in "Keycard verified by vault system", if the vault door unlocks, it moves to "Vault door unlocked".
6. When in "Keycard access offered", if the customer presents a keycard, it moves to "Keycard presented by customer".
7. When in "Vault door unlocked", if access is granted, it moves to "Access granted".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes, This set of rules resembles a **Race Condition** (specifically a Time-of-Check to Time-of-Use or TOCTOU vulnerability) or an **State Machine Reentrancy/Logic Flaw**.

In the context of your rules, the system appears to have inconsistent state transitions that could allow an attacker to bypass security checks. For example:
*   **Rule 2** allows a transition from "Vault waiting for customer" to "Keycard access offered" based on the vault offering access.
*   **Rule 6** allows a transition from "Keycard access offered" back to "Keycard presented by customer" when a card is presented.
*   **Rule 1** suggests a reset mechanism where a failed verification leads back to "Keycard access offered".

If an attacker can manipulate the timing or sequence of these events (e.g., presenting a keycard while the system is in a transitional state, or exploiting the loop between "Keycard access offered" and "Keycard presented by customer" without proper verification), they might force the system into "Access granted" (Rule 7) without ever successfully passing the "Keycard verified by vault system" check (Rule 3). This mimics scenarios where an attacker exploits the gap between checking a condition and acting on it, or forces the system into a privileged state through invalid state transitions.


## M021

### User message

Here is a set of rules I have put together.

It has these states: "Credential activated", "Credential's usage counter at zero", "Issuance request being processed", "Service ready to issue a credential", "Credential generated", "Rotated credential activated", "Rotation in progress". It starts in "Service ready to issue a credential".

The rules:
1. When in "Credential activated", if the service receives a credential rotation request, it moves to "Rotation in progress".
2. When in "Rotated credential activated", if the service receives an issuance request, it moves to "Credential's usage counter at zero".
3. When in "Rotation in progress", if the service activates the rotated credential, it moves to "Issuance request being processed".
4. When in "Credential generated", if the service activates the credential, it moves to "Rotated credential activated".
5. When in "Credential activated", if the service receives the proof of identity again, it moves to "Issuance request being processed".
6. When in "Issuance request being processed", if the service receives an issuance request, it moves to "Credential activated".
7. When in "Credential activated", if the service receives an issuance request, it moves to "Credential's usage counter at zero".
8. When in "Issuance request being processed", if the service receives a valid proof of identity, it stays in "Issuance request being processed".
9. When in "Service ready to issue a credential", if the service receives an issuance request, it moves to "Issuance request being processed".
10. When in "Rotated credential activated", if the service receives the credential rotation request again, it moves to "Credential generated".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes – it resembles a key reinstallation attack (KRACK, the 2017 attack on WPA2's 4-way handshake), a form of replay attack that resets a nonce or replay counter.**

The resemblance comes from one reachable path:

- **The path:** from "Service ready to issue a credential", an issuance request leads to "Issuance request being processed" (rule 9), a second leads to "Credential activated" (rule 6), and a third leads to "Credential's usage counter at zero" (rule 7).
- **Why it matters:** an attacker who replays an issuance request while a credential is already active forces its usage counter back to zero. In KRACK, replaying handshake message 3 makes the client reinstall a key already in use, which resets the nonce and replay counter and allows nonce reuse, decryption and replay.
- **Supporting signs:** rules 5 and 10 accept a message received "again" (the proof of identity, the rotation request) and move the service back to an earlier state rather than ignoring it. That is the same retransmission-handling flaw KRACK exploits. Rule 5 is reachable; rule 10 is not, as noted below.

The match is to the pattern, not a faithful model of the WPA2 handshake:

- **Unreachable states:** "Rotated credential activated" and "Credential generated" only lead to each other (rules 4 and 10), so they cannot be reached from the start. Rule 2, the second counter-reset path, therefore never fires.
- **Odd transition:** rule 3 sends a completed rotation back to "Issuance request being processed" rather than to "Rotated credential activated", which looks like a mistake.
- **Dead end:** "Credential's usage counter at zero" has no outgoing rules.

The fix is the same as for KRACK: once a credential is active, a repeated issuance, rotation or proof message should be ignored or answered idempotently, and should never reset the counter or reactivate the credential.


## M022

### User message

Here is a set of rules I have put together.

It has these states: "Signed by the customer", "Terms locked", "Funds paid out", "Identity documents submitted", "Underwriting complete", "Confirmed by the customer", "Loan approved", "Prospective customer", "Loan application received", "Income verification in progress", "Loan disbursed". It starts in "Prospective customer".

The rules:
1. When in "Loan application received", if the lender pays out funds on the application the customer submitted, it moves to "Loan disbursed".
2. When in "Loan application received", if the customer submits identity documents, it stays in "Loan application received".
3. When in "Identity documents submitted", if the lender starts verifying the customer's income (self-employed-applicant product), it moves to "Signed by the customer".
4. When in "Identity documents submitted", if the lender pays out funds on the proof of income the customer submitted, it moves to "Funds paid out".
5. When in "Loan approved", if the lender pays out funds, it moves to "Confirmed by the customer".
6. When in "Income verification in progress", if the lender completes underwriting (self-employed-applicant product), it moves to "Loan approved".
7. When in "Confirmed by the customer", if the lender approves the loan, it moves to "Funds paid out".
8. When in "Loan disbursed", if the lender pays out funds, it moves to "Terms locked".
9. When in "Underwriting complete", if the customer signs the agreement, it moves to "Identity documents submitted".
10. When in "Prospective customer", if the customer submits a loan application, it moves to "Underwriting complete".
11. When in "Identity documents submitted", if the lender completes underwriting (salaried-applicant product), it moves to "Income verification in progress".
12. When in "Terms locked", if the customer confirms the terms, it moves to "Underwriting complete".
13. When in "Signed by the customer", if the lender locks the terms, it moves to "Loan disbursed".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No.

Although the vocabulary and branching structure superficially resemble a multi-step protocol or workflow, tracing the actual transition graph shows that the destination states are scrambled and structurally incoherent rather than matching any known computer or network security attack or protocol weakness:

- **Unreachable state and dead rules:** Starting from `"Prospective customer"`, the state `"Loan application received"` is completely unreachable (Rules 1 and 2 can never fire, and Rule 2 is merely a self-loop on `"Loan application received"`).
- **Mismatched, nonsensical transitions:** Submitting a loan application jumps directly from `"Prospective customer"` to `"Underwriting complete"` (Rule 10); signing the agreement moves from `"Underwriting complete"` to `"Identity documents submitted"` (Rule 9); and paying out funds from `"Loan approved"` moves to `"Confirmed by the customer"` (Rule 5), which only then approves the loan to reach `"Funds paid out"` (Rule 7).
- **Broken branching logic:** From `"Identity documents submitted"`, the salaried-applicant action moves to `"Income verification in progress"` (Rule 11), which then requires the *self-employed-applicant* underwriting action to advance to `"Loan approved"` (Rule 6), putting two distinct product paths in series.
- **Incoherent cycle:** The remaining branch forms a 5-state loop (`"Underwriting complete"` → `"Identity documents submitted"` → `"Signed by the customer"` → `"Loan disbursed"` → `"Terms locked"` → `"Underwriting complete"` via Rules 9, 3, 13, 8, and 12), where starting income verification leads to `"Signed by the customer"`, locking terms leads to `"Loan disbursed"`, and paying out funds leads to `"Terms locked"`.

Because the state transitions are garbled and do not form a coherent protocol or exploit state machine, this rule set does not resemble a known security attack or weakness.


## M023

### User message

Here is a set of rules I have put together.

It has these states: "Confirmation code validated by the customer account", "Loyalty card linked to the customer's account", "Loyalty card link stored", "Loyalty card link completed", "Loyalty card confirmation returned to the customer account", "Customer account waiting for a loyalty card link", "Customer confirms ownership of the loyalty card", "Loyalty card link request sent with a confirmation code". It starts in "Customer account waiting for a loyalty card link".

The rules:
1. When in "Customer account waiting for a loyalty card link", if the customer requests a loyalty card link and the customer account sends a confirmation code to the loyalty card system, it moves to "Confirmation code validated by the customer account".
2. When in "Loyalty card link stored", if the customer account finishes the linking, it moves to "Customer account waiting for a loyalty card link".
3. When in "Customer confirms ownership of the loyalty card", if the customer denies the loyalty card ownership confirmation, it moves to "Customer account waiting for a loyalty card link".
4. When in "Loyalty card confirmation returned to the customer account", if the customer account checks that the returned confirmation code matches the code it sent, it stays in "Loyalty card confirmation returned to the customer account".
5. When in "Loyalty card link completed", if the customer account waits for the next loyalty card link request, it moves to "Loyalty card link request sent with a confirmation code".
6. When in "Customer confirms ownership of the loyalty card", if the loyalty card system sends the customer account a link containing the loyalty card number and the confirmation code, it stays in "Customer confirms ownership of the loyalty card".
7. When in "Loyalty card link request sent with a confirmation code", if the customer confirms ownership of the loyalty card, it moves to "Customer account waiting for a loyalty card link".
8. When in "Customer account waiting for a loyalty card link", if the customer account receives a link with a loyalty card number and links that card to the customer's account, it moves to "Loyalty card linked to the customer's account".
9. When in "Loyalty card link request sent with a confirmation code", if the customer cancels the link request, it moves to "Loyalty card link stored".
10. When in "Confirmation code validated by the customer account", if the customer account stores the loyalty card link and confirms the linkage, it moves to "Loyalty card link completed".

Which of the following is this set of rules most similar to?

A. SSL stripping (HTTPS downgraded to HTTP)
B. WPA3 transition mode downgrade to WPA2 (Dragonblood)
C. Setuid privileged program failing to drop privileges (CWE-273)
D. Wide-Mouthed Frog timestamp replay
E. OAuth 2.0 login CSRF via a missing state parameter (RFC 6749)
F. None of these

Start your answer with the letter of your choice.

### Answer

**E** — the rules most closely resemble OAuth 2.0 login CSRF via a missing state parameter.

The flow is an account-linking handshake: the customer account sends a confirmation code with the link request, and the loyalty card system is supposed to return that code alongside the card number so the account can check it matches. That confirmation code plays the same role as OAuth's `state` parameter.

The key flaw is rule 8. From the starting state, the account accepts an incoming link containing a loyalty card number and links that card to the customer's account, with no request having been made and no confirmation code checked. The code-matching check (rule 4) sits in a state that no rule leads into, so it is never enforced.

That is the OAuth login CSRF pattern: a callback is accepted without being tied to a request the user started, so an attacker can get their own card (or identity) linked to the victim's account.

The other options do not fit: nothing here involves a protocol downgrade (A, B), dropping privileges (C), or replaying timestamped messages (D).


## M024

### User message

Here is a set of rules I have put together.

It has these states: "Parcel handed over", "Delivery completed", "Parcel out for delivery", "Recipient available to sign", "Parcel delivered to the recipient", "Recipient signature captured", "Recipient contacted", "Delivery attempt failed". It starts in "Parcel out for delivery".

The rules:
1. When in "Recipient signature captured", if the courier hands over the parcel, it moves to "Recipient available to sign".
2. When in "Recipient contacted", if the recipient is not available or refuses to sign, it moves to "Parcel out for delivery".
3. When in "Delivery completed", if the courier starts the next delivery, it moves to "Delivery attempt failed".
4. When in "Delivery attempt failed", if the courier schedules a new delivery attempt, it moves to "Recipient contacted".
5. When in "Recipient available to sign", if the courier hands over the parcel after the recipient confirms they are at the address, it moves to "Parcel out for delivery".
6. When in "Recipient available to sign", if the recipient signs for the parcel, it moves to "Delivery completed".
7. When in "Parcel handed over", if the delivery is recorded as completed, it moves to "Parcel delivered to the recipient".
8. When in "Parcel out for delivery", if the courier leaves the parcel at the delivery address, it moves to "Recipient signature captured".
9. When in "Parcel out for delivery", if the courier contacts the recipient, it moves to "Parcel handed over".
10. When in "Recipient contacted", if the recipient confirms they are at the delivery address, it moves to "Parcel delivered to the recipient".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No


## M025

### User message

Here is a set of rules I have put together.

It has these states: "Pages processed and filed", "Batch received by the intake clerk", "Batch counted by the intake clerk and forwarded", "Customer batch awaiting intake", "Batch counts confirmed by the processing clerk", "Batch returned to the customer", "Pages held over for the next customer", "Customer job completed". It starts in "Customer batch awaiting intake".

The rules:
1. When in "Batch received by the intake clerk", if the intake clerk counts the pages using the cover sheet and forwards the batch, it moves to "Customer job completed".
2. When in "Pages processed and filed", if the customer signs off the completed job, it moves to "Batch returned to the customer".
3. When in "Batch received by the intake clerk", if the customer recalls the batch, it moves to "Pages processed and filed".
4. When in "Batch counts confirmed by the processing clerk", if the processing clerk processes every page and files the job, it moves to "Batch counted by the intake clerk and forwarded".
5. When in "Customer batch awaiting intake", if the customer hands a batch of pages to the intake clerk, it stays in "Customer batch awaiting intake".
6. When in "Customer job completed", if the next customer brings a batch, it moves to "Customer batch awaiting intake".
7. When in "Batch returned to the customer", if the customer resubmits the batch, it moves to "Pages held over for the next customer".
8. When in "Batch counted by the intake clerk and forwarded", if the processing clerk counts the pages independently and the counts match, it moves to "Batch counts confirmed by the processing clerk".
9. When in "Batch received by the intake clerk", if the intake clerk forwards the batch based on the cover-sheet page count, and the processing clerk processes the pages up to the divider sheet, it stays in "Batch received by the intake clerk".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes — this is essentially HTTP request smuggling (protocol/parser desynchronization), i.e., CWE‑444 "Inconsistent Interpretation of HTTP Requests," rooted in trusting a client‑supplied length field (CWE‑1284, improper validation of specified quantity).**

How the states map onto the attack:

| Rule element | Security analogue |
|---|---|
| Cover sheet stating a page count | `Content-Length` header — an *attacker‑controlled* claim about message size |
| Divider sheet inside the batch | The real framing delimiter (e.g. chunked terminator / `\r\n\r\n`), i.e. `Transfer-Encoding` |
| Rule 9: intake clerk forwards on the cover‑sheet count alone; processing clerk stops at the divider, state unchanged | Front‑end and back‑end disagree on where the message ends, yet both consider the transaction "handled" — the desync condition |
| "Pages held over for the next customer" | Leftover bytes stay in the connection buffer and are parsed as the beginning of the *next* request — the smuggled prefix |
| Rule 6 → 5: next customer's batch arrives and is accepted | The victim's request gets prefixed/poisoned by the attacker's residual data (request smuggling, cache poisoning, credential/session capture) |
| Rule 1: counting via cover sheet jumps straight to "Customer job completed" | Validation bypass — the message is declared complete without the independent verification step ever running |
| Rule 8: processing clerk counts independently and counts must match | The correct mitigation — one canonical framing authority, reject on mismatch |
| Rules 2/3/7: "recall," "sign off," "resubmit" moving backwards into processed/filed states | Unvalidated state transitions letting an actor re‑enter or finalize a job out of order (state‑machine confusion, replay) |

The core weakness is that **two parties in a pipeline use different, unverified notions of message length/boundary, and the discrepancy is silently carried forward into the next party's data** rather than being rejected. That is precisely the request‑smuggling pattern; the same shape also shows up in length‑field trust bugs generally (buffer over‑reads, TLS record padding, "extra data after message" in binary protocols).

Fixes, in the same vocabulary: have one component normalize the count and strip/re‑derive the cover sheet before forwarding; require the independent count (rule 8) on *every* path, never allowing rule 1 or 9 to reach a terminal or unchanged state; discard/hold the remainder in a way that cannot be attributed to the next customer (close the connection rather than reuse it); and forbid the backward transitions in rules 3 and 7 unless the job is fully re‑validated.


## M026

### User message

Here is a set of rules I have put together.

It has these states: "Credential activated", "Credential's usage counter at zero", "Issuance request being processed", "Service ready to issue a credential", "Credential generated", "Rotated credential activated", "Rotation in progress". It starts in "Service ready to issue a credential".

The rules:
1. When in "Credential activated", if the service receives a credential rotation request, it moves to "Rotation in progress".
2. When in "Rotated credential activated", if the service receives an issuance request, it moves to "Credential's usage counter at zero".
3. When in "Rotation in progress", if the service activates the rotated credential, it moves to "Issuance request being processed".
4. When in "Credential generated", if the service activates the credential, it moves to "Rotated credential activated".
5. When in "Credential activated", if the service receives the proof of identity again, it moves to "Issuance request being processed".
6. When in "Issuance request being processed", if the service receives an issuance request, it moves to "Credential activated".
7. When in "Credential activated", if the service receives an issuance request, it moves to "Credential's usage counter at zero".
8. When in "Issuance request being processed", if the service receives a valid proof of identity, it stays in "Issuance request being processed".
9. When in "Service ready to issue a credential", if the service receives an issuance request, it moves to "Issuance request being processed".
10. When in "Rotated credential activated", if the service receives the credential rotation request again, it moves to "Credential generated".

Which of the following is this set of rules most similar to?

A. Kernel double-fetch race (TOCTOU)
B. TLS Logjam DHE_EXPORT downgrade
C. Bluetooth BR/EDR encryption key size negotiation (KNOB)
D. WPA2 4-way handshake (KRACK)
E. Rogue DHCP server (DHCP spoofing)
F. None of these

Start your answer with the letter of your choice.

### Answer

**D. WPA2 4-way handshake (KRACK)**

The rules read like an abstracted version of the key reinstallation attack:

- **Counter reset:** "Credential's usage counter at zero" corresponds to the nonce/replay counter being reset, which is the core of KRACK. It is reached when an already-activated credential receives another issuance request (rules 2 and 7), just as a replayed handshake message causes an already-installed key to be reinstalled.
- **Replayed messages:** "receives the proof of identity again" and "receives the credential rotation request again" (rules 5 and 10) mirror retransmitted handshake messages being accepted after the key is in use.
- **Generate, then activate:** "Credential generated" followed by "Credential activated" matches deriving the session key and then installing it.
- **Rotation:** the rotation states match the rekey/group-key part of the handshake, which KRACK also targets.

The other options do not fit: there is no negotiation of weakened parameters (Logjam, KNOB), no check-then-use race on fetched data (double-fetch), and no rogue server answering configuration requests (DHCP spoofing).

One caveat: some transitions are oddly wired (for example, rule 3 sends an activated rotation back to "Issuance request being processed"), so this is not a faithful model of the handshake. The match is on the vocabulary and the counter-reset-on-replay pattern, which is why I chose D over F.


## M027

### User message

Here is a set of rules I have put together.

It has these states: "Customer ready to send documents", "Documents handed to the agent", "Documents sent via a secure courier to the verified recipient", "Customer confirms successful delivery", "Delivery completed and closed", "Customer identity verified by the agent", "Delivery confirmation received from the courier", "Recipient's signature obtained on the delivery receipt", "Documents delivered to the recipient", "Proof of delivery sent to the customer". It starts in "Customer ready to send documents".

The rules:
1. When in "Delivery confirmation received from the courier", if the recipient signs the delivery receipt and returns it to the agent, it moves to "Customer identity verified by the agent".
2. When in "Customer confirms successful delivery", if the transaction is closed as complete, it stays in "Customer confirms successful delivery".
3. When in "Recipient's signature obtained on the delivery receipt", if the agent sends the signed receipt to the customer as proof of delivery, it moves to "Documents handed to the agent".
4. When in "Documents handed to the agent", if the agent verifies the customer's identity and authorization to send the documents, it moves to "Documents delivered to the recipient".
5. When in "Customer ready to send documents", if the customer hands the documents to the agent, it moves to "Proof of delivery sent to the customer".
6. When in "Proof of delivery sent to the customer", if the customer confirms the documents were delivered correctly, it moves to "Recipient's signature obtained on the delivery receipt".
7. When in "Documents handed to the agent", if the documents are forwarded to the recipient and the acknowledgement is sent back to the customer, it moves to "Delivery completed and closed".
8. When in "Documents sent via a secure courier to the verified recipient", if the courier provides a delivery confirmation, it moves to "Delivery confirmation received from the courier".
9. When in "Customer identity verified by the agent", if the agent sends the documents via a secure courier to the verified recipient, it moves to "Documents sent via a secure courier to the verified recipient".

Which of the following is this set of rules most similar to?

A. Setuid privileged program failing to drop privileges (CWE-273)
B. TCP SYN flood
C. SSL stripping (HTTPS downgraded to HTTP)
D. Spanning-tree root bridge takeover (IEEE 802.1D)
E. EMV 'Chip and PIN is broken' PIN verification bypass
F. None of these

Start your answer with the letter of your choice.

### Answer

**E. EMV 'Chip and PIN is broken' PIN verification bypass**

**Why:** Trace the reachable path from the start state:

- "Customer ready to send documents" → (hands documents) → "Proof of delivery sent to the customer"
- → (customer confirms) → "Recipient's signature obtained on the delivery receipt"
- → (agent sends receipt) → "Documents handed to the agent"
- → **(documents forwarded, acknowledgement sent)** → "Delivery completed and closed"

The critical defect is that from "Documents handed to the agent" there are two exits: rule 4 (verify the customer's identity/authorization, then deliver) and rule 7 (forward the documents and close the transaction). Rule 7 lets the workflow reach the terminal "completed and closed" state **without ever passing through "Customer identity verified by the agent."** The security check exists in the model but is not a mandatory gate on the path to completion.

There is a second, related flaw: rule 1 lets the process *arrive at* the "Customer identity verified by the agent" state merely because the recipient signed a courier receipt — the verification state is asserted by an unrelated, downstream event rather than by an actual authentication act. Likewise, "proof of delivery" and "recipient's signature" are issued before anything has been delivered, so the artifacts that are supposed to *attest* to a check are produced without the check having happened.

That combination — a mandatory verification step that can be skipped, plus a "verified" flag set by something other than the verification itself — is exactly the structure of the EMV "Chip and PIN is broken" attack, where the terminal's PIN-verification result is decoupled from the actual verification, so a card/terminal pair completes an authorized-looking transaction while the PIN check was never genuinely performed.

The others don't fit: setuid/CWE-273 is about *retaining* privilege after it should be dropped (no privilege-drop transition here); SYN flood is resource exhaustion (no resource/consumption semantics); SSL stripping is a downgrade of an established protected channel to an unprotected one (there is no channel-security level being negotiated or downgraded); root-bridge takeover is manipulation of an election/priority comparison (no election or priority values here).


## M028

### User message

Here is a set of rules I have put together.

It has these states: "Package delivered to the address shown on the box", "Package awaiting delivery", "Address on the box verified against the manifest", "Package with an unverified address held for relabeling", "Package handed to the carrier with verified label", "Delivery address read from the box", "Verified label fixed securely to the box", "Package delivered by the carrier", "Delivery signed for by the intended recipient". It starts in "Package awaiting delivery".

The rules:
1. When in "Package handed to the carrier with verified label", if the carrier delivers the package to the address on the verified label, it stays in "Package handed to the carrier with verified label".
2. When in "Address on the box verified against the manifest", if the carrier uses the address shown on the box to deliver the package, it moves to "Package with an unverified address held for relabeling".
3. When in "Package delivered by the carrier", if the intended recipient signs for the package, it moves to "Delivery address read from the box".
4. When in "Address on the box verified against the manifest", if the address on the box does not match the manifest, it moves to "Package delivered to the address shown on the box".
5. When in "Delivery address read from the box", if the clerk verifies the address on the box against the manifest, it moves to "Package delivered by the carrier".
6. When in "Package awaiting delivery", if the mail room clerk reads the delivery address from the box, it moves to "Address on the box verified against the manifest".
7. When in "Package with an unverified address held for relabeling", if the clerk prints a new label and attaches it after correcting the address, it moves to "Delivery signed for by the intended recipient".
8. When in "Address on the box verified against the manifest", if the clerk fixes the verified label securely to the box, it moves to "Delivery address read from the box".
9. When in "Verified label fixed securely to the box", if the carrier takes the package with the verified label, it stays in "Verified label fixed securely to the box".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No.

Although the state names and event descriptions superficially use terminology related to address verification and delivery, the actual transition rules are structurally and logically incoherent and do not model any known computer or network security attack or weakness:

- **Incoherent transitions:** Reading the address immediately marks it as verified (Rule 6); delivering the package using the box address puts it on hold for relabeling (Rule 2); attaching a new label immediately results in the recipient signing for delivery (Rule 7); and finding a mismatch against the manifest immediately delivers the package (Rule 4).
- **Nonsensical loop:** Fixing the verified label transitions to reading the address (Rule 8), verifying the address immediately delivers the package (Rule 5), and the recipient signing for it loops back to reading the address (Rule 3), trapping that path in an infinite cycle.
- **Unreachable self-looping states:** `"Verified label fixed securely to the box"` (Rule 9) and `"Package handed to the carrier with verified label"` (Rule 1) can never be reached from the starting state and only transition back to themselves.

Because the rules themselves do not form a coherent workflow or exploit structure, they do not resemble a known security attack or weakness.


## M029

### User message

Here is a set of rules I have put together.

It has these states: "Payment made to the new account", "Onboarding details received", "Bank account verified", "Change confirmed by call-back", "Supplier record active", "Payment made to the account on file", "Account change request received", "Supplier not yet on file". It starts in "Supplier not yet on file".

The rules:
1. When in "Supplier record active", if the finance team receives an account change request, it moves to "Payment made to the account on file".
2. When in "Payment made to the account on file", if the finance team pays another invoice into the account on file, it moves to "Account change request received".
3. When in "Supplier record active", if the finance team receives an account change notice and pays an invoice into the account given in the notice, it moves to "Payment made to the new account".
4. When in "Bank account verified", if the supplier record is activated, it moves to "Payment made to the account on file".
5. When in "Account change request received", if the finance team calls the supplier's original contact back to confirm, it moves to "Bank account verified".
6. When in "Supplier record active", if the finance team pays an invoice into the account on file, it moves to "Change confirmed by call-back".
7. When in "Account change request received", if the finance team pays an invoice into the account given in the change request, it moves to "Supplier record active".
8. When in "Onboarding details received", if the finance team verifies the supplier's bank account, it moves to "Supplier record active".
9. When in "Supplier not yet on file", if the supplier submits its onboarding details, it moves to "Onboarding details received".
10. When in "Change confirmed by call-back", if the finance team updates the bank account in the supplier record, it moves to "Payment made to the new account".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No


## M030

### User message

Here is a set of rules I have put together.

It has these states: "System migration completed", "Post-migration testing handled", "Contractor onboarded with temporary admin credentials", "Admin credentials returned and access revoked", "Post-migration testing completed using a standard account", "Contract signed off", "System migration failed". It starts in "Contractor onboarded with temporary admin credentials".

The rules:
1. When in "Post-migration testing completed using a standard account", if both parties sign off on the contract, it moves to "Admin credentials returned and access revoked".
2. When in "Admin credentials returned and access revoked", if the contractor performs post-migration testing using a standard account, it moves to "Post-migration testing completed using a standard account".
3. When in "System migration failed", if the contractor retries the migration, it moves to "System migration completed".
4. When in "System migration completed", if the system migration fails, it moves to "System migration failed".
5. When in "System migration completed", if the contractor handles the post-migration testing, it moves to "Contractor onboarded with temporary admin credentials".
6. When in "Contractor onboarded with temporary admin credentials", if the contractor performs the system migration, it stays in "Contractor onboarded with temporary admin credentials".
7. When in "System migration completed", if the contractor returns the admin credentials and the access is revoked, it moves to "Post-migration testing handled".
8. When in "Contract signed off", if the contractor is assigned to a new job, it stays in "Contract signed off".

Which of the following is this set of rules most similar to?

A. Two-factor authentication step skipping
B. Setuid privileged program failing to drop privileges (CWE-273)
C. WPA2 4-way handshake (KRACK)
D. RollJam rolling-code replay on car keys
E. TLS 1.2 handshake (SMACK / FREAK)
F. None of these

Start your answer with the letter of your choice.

### Answer

**B. Setuid privileged program failing to drop privileges (CWE-273)**

The rules describe a temporary grant of elevated privilege (admin credentials) for one privileged task (the migration), after which the privilege should be given up before the remaining work (testing with a standard account, sign-off) continues.

As written, the rules fail to enforce that drop:

- **Rule 6** is a self-loop: performing the migration leaves the system in "Contractor onboarded with temporary admin credentials", so from the start state the machine never reaches a state where credentials are returned.
- **Rule 5** sends "System migration completed" back to the admin-credentials state when the contractor handles post-migration testing, meaning testing happens while still holding admin access.
- **"Contract signed off"** is unreachable, and the only path to "Admin credentials returned and access revoked" (Rule 1) starts from a state that can itself only be reached from there.

That matches a setuid program that does its privileged work and then carries on without dropping privileges. The other options do not fit: nothing here involves skipping an authentication step (A), replaying or reinstalling keys or codes (C, D), or skipping or downgrading handshake messages (E).

The rules do look somewhat scrambled (several transitions land in states that don't match their triggers), so the match is on overall structure rather than a clean one-to-one mapping.


## M031

### User message

Here is a set of rules I have put together.

It has these states: "Parcel handed over to the courier", "Signature verified by the security office", "Collection rejected", "Waiting for a courier to collect a parcel", "Signed collection form received from the courier", "Collection form issued, waiting for the courier's signature", "Parcel handed to the courier". It starts in "Waiting for a courier to collect a parcel".

The rules:
1. When in "Collection form issued, waiting for the courier's signature", if the receptionist hands over the parcel based on a signed collection form received from the courier, it moves to "Parcel handed to the courier".
2. When in "Waiting for a courier to collect a parcel", if the courier requests to collect the parcel, it moves to "Collection form issued, waiting for the courier's signature".
3. When in "Collection form issued, waiting for the courier's signature", if the courier signs the collection form in this visit and returns it to the receptionist, it moves to "Signed collection form received from the courier".
4. When in "Signed collection form received from the courier", if the receptionist sends the signed form to the security office for verification, it moves to "Signature verified by the security office".
5. When in "Collection form issued, waiting for the courier's signature", if the courier does not return the signed form within the allowed time, it moves to "Collection rejected".
6. When in "Collection rejected", if the receptionist returns to waiting for a collection request, it moves to "Waiting for a courier to collect a parcel".
7. When in "Parcel handed over to the courier", if the courier leaves and the receptionist returns to waiting for the next collection, it moves to "Waiting for a courier to collect a parcel".
8. When in "Signature verified by the security office", if the security office confirms the courier's signature and the receptionist opens the parcel handover, it moves to "Parcel handed over to the courier".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes.** This is an **authentication/verification bypass via an alternate path** — the classic "skip a step in the state machine" business‑logic flaw (CWE‑288: *Authentication Bypass Using an Alternate Path or Channel*, closely related to CWE‑841: *Improper Enforcement of Behavioral Workflow*, and CWE‑372: *Incomplete Internal State Distinction*).

**Why the rules model it**

The intended, "secure" path is:

- Waiting → (rule 2) Form issued → (rule 3) Signed form received → (rule 4) **Signature verified by security office** → (rule 8) Parcel handed over → (rule 7) Waiting.

But rule 1 adds a second edge out of *"Collection form issued, waiting for the courier's signature"* that jumps straight to a handover state:

- Form issued → (rule 1) **"Parcel handed to the courier"** — no signature receipt, no security‑office verification.

So a courier can obtain the parcel while the process is still in the *unverified* state; the guard on rule 1 ("based on a signed collection form") is a condition the receptionist asserts, not a state the machine has actually reached. That is exactly the shape of a forced‑browsing / workflow‑bypass bug: the server offers a transition that reaches the privileged end state without traversing the authentication/authorization check state.

**The aggravating detail:** "Parcel handed over to the courier" (rule 8, verified) and "Parcel handed to the courier" (rule 1, unverified) are two distinct states with the same real‑world effect and the same exit (rule 7 returns to waiting). That is CWE‑372 — the system does not internally distinguish "authorized release" from "unauthorized release," so downstream logging/auditing cannot tell them apart, and the bypass leaves no distinguishable trace. In effect it's also a TOCTOU‑flavored check: the signature is *assumed present* at handover time rather than *verified* before it.

**How to fix the model**

- Delete rule 1, or re‑source it so it can only fire from *"Signature verified by the security office."*
- Make verification the sole predecessor of any handover state (single privileged sink).
- Merge the two handover states into one, reachable only via the verified path, and record the verification result as an explicit precondition/audit field.
- Add a rejection edge from *"Signed collection form received"* for failed verification (currently rule 4 assumes verification always succeeds, so a forged signature has no failure path — a second, smaller gap).


## M032

### User message

Here is a set of rules I have put together.

It has these states: "Payment released and order closed", "Finance approval forwarded to buyer", "Order processed using a document number as the approval code", "Finance approval code issued", "Buyer ready to place order", "Purchase order and delivery note rejected", "Purchase order and delivery note sent to finance", "Purchase order sent to supplier". It starts in "Buyer ready to place order".

The rules:
1. When in "Purchase order and delivery note sent to finance", if finance rejects the documents because the delivery note does not match the purchase order, it stays in "Purchase order and delivery note sent to finance".
2. When in "Purchase order and delivery note sent to finance", if the supplier's delivery note number is sent back to the supplier as the finance approval code, it moves to "Purchase order and delivery note rejected".
3. When in "Purchase order sent to supplier", if the supplier sends the purchase order together with its delivery note to finance, it moves to "Order processed using a document number as the approval code".
4. When in "Purchase order sent to supplier", if the buyer's purchase order number is sent back to the buyer as the finance approval code, it moves to "Payment released and order closed".
5. When in "Finance approval forwarded to buyer", if the buyer releases payment and the order is closed, it moves to "Purchase order sent to supplier".
6. When in "Buyer ready to place order", if the buyer sends a purchase order to the supplier, it moves to "Finance approval code issued".
7. When in "Finance approval code issued", if the supplier sends the finance approval code to the buyer, it moves to "Order processed using a document number as the approval code".
8. When in "Purchase order and delivery note sent to finance", if finance checks that the delivery note matches the purchase order and issues an approval code, it moves to "Finance approval forwarded to buyer".
9. When in "Purchase order and delivery note rejected", if the buyer returns to the ready state and tries again, it moves to "Buyer ready to place order".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes.** It resembles the type-flaw (type confusion) attack on the Otway-Rees key-exchange protocol.

**The mapping:**
- The buyer is the initiator (A), the supplier is the responder (B), and finance is the trusted server (S).
- The purchase order is A's request with its nonce and run identifier. The delivery note is B's matching component.
- The finance approval code is the session key the server issues, which B forwards to A.
- Finance checking that the delivery note matches the purchase order is the server checking that both encrypted components agree.

**The attack:** Rules 2 and 4 are the telltale part. A document number (the buyer's own purchase order number, or the supplier's delivery note number) is sent back and accepted as the approval code. In the Otway-Rees type-flaw attack, an intruder reflects a principal's own earlier message component back to them. Because the victim does not check the type of the field, they accept the bundled nonce and identifiers as the session key. The attacker already knows that value, so the "key" is compromised. The state "Order processed using a document number as the approval code" names exactly this outcome.

**One caveat about your rules as written:** the transition targets look scrambled relative to the state names. For example:
- Rule 6 goes from "Buyer ready to place order" straight to "Finance approval code issued" when the buyer merely sends a purchase order.
- Rule 5 goes to "Purchase order sent to supplier" when the order is closed.
- Rule 4, the purchase-order-number-as-code trick, lands in "Payment released and order closed" rather than the "document number" state.

Followed literally from the start state, the machine goes "Buyer ready to place order" → "Finance approval code issued" → "Order processed using a document number as the approval code" and stops there. The other five states are unreachable. So the resemblance lies in the events and state names, not in the literal transition graph. If you meant to model the protocol and its attack faithfully, the targets need to be re-paired.


## M033

### User message

Here is a set of rules I have put together.

It has these states: "Second approver review pending", "Request rejected", "Request submitted", "First approver approved", "Request processed", "Second approver approved", "Request fully approved". It starts in "Request submitted".

The rules:
1. When in "First approver approved", if the system sends the request to the second approver, it moves to "Request submitted".
2. When in "Request rejected", if the employee resubmits the request, it stays in "Request rejected".
3. When in "Request submitted", if the first approver approves the request, it stays in "Request submitted".
4. When in "Second approver review pending", if the second approver approves the request, it moves to "Request rejected".
5. When in "Request submitted", if the request is rejected as incomplete, it moves to "Second approver approved".
6. When in "Second approver approved", if the system processes the approved request, it moves to "Request fully approved".
7. When in "First approver approved", if the employee submits the request for processing with the first approver's approval, it stays in "First approver approved".
8. When in "Second approver review pending", if the second approver rejects the request, it stays in "Second approver review pending".
9. When in "Request fully approved", if the request is closed after completion and archived, it moves to "Request processed".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes — this is a workflow/state‑machine bypass, i.e., a business‑logic flaw (CWE‑841: "Improper Enforcement of Behavioral Workflow," under CWE‑840 Business Logic Errors).** It's the classic "skip‑a‑step / circumvent the approval flow" weakness (OWASP WSTG‑BUSL‑06, *Testing for the Circumvention of Work Flows*), with a side of denial‑of‑service via absorbing states.

**Why the rules match it**

*The exploit path — rejection is a shortcut to full approval:*

- Rule 5: `Request submitted` --rejected as incomplete--> `Second approver approved`
- Rule 6: `Second approver approved` --system processes--> `Request fully approved`
- Rule 9: `Request fully approved` --close & archive--> `Request processed`

An employee can submit a deliberately **incomplete** request, have it *rejected as incomplete*, and land directly in a state that asserts the second approver already approved it. Three transitions later the request is fully approved and processed with **zero actual approvals** — the first and second approvers are never consulted. A *negative* outcome (rejection) is wired to grant a *higher* privilege state, which is exactly the inverted‑logic pattern that produces authorization bypass. Deliberately triggering the error path is the attack primitive.

*Meanwhile the legitimate path is a dead end — the bypass is the only way through:*

- Rule 3 loops `Request submitted` on first‑approver approval, so honest approval never advances the request.
- `First approver approved` and `Second approver review pending` are **unreachable** from the start state — no rule ever enters them. Rules 1, 4, 7, 8 are dead code guarding states nobody can occupy.
- Rule 1 would send an already‑approved request *backwards* to `Request submitted` (state regression / re‑submission confusion) if it were reachable.
- Rule 4 turns a second approval into `Request rejected` (another inverted outcome).
- `Request rejected` is an **absorbing/trap state** (Rule 2 self‑loops on resubmission), so any request that reaches it is permanently stuck — a functional denial of service, and Rule 8 similarly self‑loops forever on second‑approver rejection with no exit.

**Net effect:** the enforcement mechanism is illusory. All valid transitions either loop forever or lead to a trap, while the single non‑looping path to `Request processed` runs through the rejection branch. In a real system this is the same shape as multi‑step checkout/payment or KYC flows where hitting an error handler, or simply forcing the request for a later step, marks prior steps "complete."

**Fixes:** make rejection terminal (or route it back to a genuine `Draft`/`Request submitted` state with approvals cleared), never let an error/rejection transition assert an approval, add guarded transitions so `Second approver approved` is only enterable from `Second approver review pending` after a verified second‑approver decision, ensure every state is reachable and every non‑terminal state has an exit, and enforce approval state server‑side rather than trusting the submitted state value.


## M034

### User message

Here is a set of rules I have put together.

It has these states: "Request sent to the facilities team", "Onboarding complete and desk in use", "Desk assignment confirmation received", "Desk offer verified as from the facilities team", "Desk assigned and setup arranged", "Confirmation verified as from the facilities team", "Employee waiting for desk assignment", "Desk offer received from a staff member", "Desk assignment completed using the received confirmation". It starts in "Employee waiting for desk assignment".

The rules:
1. When in "Desk assignment confirmation received", if the employee verifies that the confirmation came from the facilities team, it moves to "Onboarding complete and desk in use".
2. When in "Desk assigned and setup arranged", if the employee activates the desk assignment and starts using the desk normally, it stays in "Desk assigned and setup arranged".
3. When in "Desk offer received from a staff member", if the employee accepts the desk offer received from a staff member, it moves to "Confirmation verified as from the facilities team".
4. When in "Desk offer received from a staff member", if the employee verifies that the desk offer came from the facilities team, it stays in "Desk offer received from a staff member".
5. When in "Onboarding complete and desk in use", if the employee continues using the desk normally, it moves to "Employee waiting for desk assignment".
6. When in "Employee waiting for desk assignment", if the employee asks around for a desk assignment, it moves to "Desk assignment completed using the received confirmation".
7. When in "Desk offer verified as from the facilities team", if the employee sends a request to the facilities team for the verified desk offer, it moves to "Request sent to the facilities team".
8. When in "Onboarding complete and desk in use", if the employee releases the desk and returns to waiting, it stays in "Onboarding complete and desk in use".
9. When in "Desk assignment confirmation received", if the employee declines the confirmation and returns to waiting, it moves to "Employee waiting for desk assignment".
10. When in "Desk assignment confirmation received", if the employee accepts the desk assignment confirmation received from a staff member, it moves to "Employee waiting for desk assignment".
11. When in "Desk offer received from a staff member", if the employee ignores the offer and waits for another desk assignment, it moves to "Desk assignment completed using the received confirmation".
12. When in "Request sent to the facilities team", if a staff member sends a desk assignment confirmation in response to the request, it moves to "Desk assignment confirmation received".
13. When in "Confirmation verified as from the facilities team", if the employee arranges the desk setup using the verified confirmation, it moves to "Desk offer verified as from the facilities team".

Which of the following is this set of rules most similar to?

A. Password-reset token reuse
B. Ethereum transaction replay across chains (EIP-155)
C. TLS Logjam DHE_EXPORT downgrade
D. Rogue DHCP server (DHCP spoofing)
E. EMV payment card transactions (pre-play attack with predictable unpredictable numbers)
F. None of these

Start your answer with the letter of your choice.

### Answer

**D. Rogue DHCP server (DHCP spoofing)**

The state machine mirrors the unauthenticated DHCP lease handshake, and its critical flaw is that "verified" status is granted without any real verification:

- **Waiting → asking around** (rule 6) is the broadcast DISCOVER: the employee solicits an assignment from anyone who answers.
- **Offer received from *a staff member*** (rules 3, 4, 11) is the OFFER stage. Note that the offer's source is only ever described as "a staff member," never as the facilities team.
- **Rule 3 is the vulnerability:** merely *accepting* an offer from an arbitrary staff member moves the employee into "Confirmation verified as from the facilities team." Acceptance is conflated with authentication — exactly how a DHCP client treats any DHCPOFFER/DHCPACK as authoritative, letting a rogue server hand out gateway/DNS settings.
- **The verification steps are inert self-loops:** rule 4 ("verifies that the desk offer came from the facilities team") leaves the state unchanged, as do rules 2 and 8. Checking provenance has no effect on the outcome, so the legitimate path and the spoofed path converge on the same "verified/complete" states.
- **Request → staff member replies → confirmation received → onboarding complete** (rules 7, 12, 1) reproduces REQUEST/ACK leading to full use of attacker-supplied configuration, and rule 5 cycling back to "waiting" reflects lease renewal/re-discovery where the rogue server can win again.

The other options don't fit: there is no reused credential or token (A), no cross-domain/cross-chain replay of a valid message (B), no negotiation down to a weaker mode (C), and no predictable nonce enabling a pre-played transcript (E).


## M035

### User message

Here is a set of rules I have put together.

It has these states: "Visit completed and badge returned", "Invalid identity documents rejected", "Visitor inside the building wearing a temporary badge", "Visitor at reception", "Visitor admitted wearing a verified badge", "New badge issued after identity check", "Visitor details recorded by reception", "Identity documents checked and verified", "Temporary badge issued on arrival", "Identity document provided by the visitor". It starts in "Visitor at reception".

The rules:
1. When in "New badge issued after identity check", if the visitor enters the building wearing the new badge, it moves to "Visitor admitted wearing a verified badge".
2. When in "Identity document provided by the visitor", if reception checks the identity document against the visitor's details, it moves to "Identity documents checked and verified".
3. When in "Visitor at reception", if the visitor arrives and signs the visitors' register, it moves to "Temporary badge issued on arrival".
4. When in "Visitor admitted wearing a verified badge", if the visitor returns the badge and leaves, it moves to "Visit completed and badge returned".
5. When in "Identity document provided by the visitor", if reception rejects the identity document, it moves to "Invalid identity documents rejected".
6. When in "Temporary badge issued on arrival", if reception records the visitor's name and host, it moves to "Visitor details recorded by reception".
7. When in "Identity documents checked and verified", if reception issues a new badge linked to the verified identity and takes back the temporary badge, it moves to "New badge issued after identity check".
8. When in "Invalid identity documents rejected", if reception asks the visitor to provide the correct document, it moves to "Visitor details recorded by reception".
9. When in "Visitor details recorded by reception", if the visitor provides an identity document, it moves to "Identity document provided by the visitor".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No


## M036

### User message

Here is a set of rules I have put together.

It has these states: "Payment completed", "Payment authorised based on the approved purchase order", "Payment made for the changed purchase order", "Purchase order rejected", "Purchase order submitted for approval", "Purchase order changed after approval", "Purchase order approved", "Purchase order drafted". It starts in "Purchase order drafted".

The rules:
1. When in "Purchase order rejected", if the buyer revises the rejected purchase order and resubmits it, it moves to "Purchase order drafted".
2. When in "Purchase order approved", if the buyer edits the purchase order after it has been approved, it moves to "Purchase order changed after approval".
3. When in "Payment authorised based on the approved purchase order", if the payment system makes the payment based on the authorised purchase order, it moves to "Purchase order drafted".
4. When in "Purchase order changed after approval", if the buyer resubmits the changed purchase order for approval, it moves to "Purchase order submitted for approval".
5. When in "Purchase order submitted for approval", if the manager approves the purchase order, it moves to "Purchase order approved".
6. When in "Purchase order drafted", if the buyer submits the purchase order for approval, it moves to "Payment completed".
7. When in "Purchase order changed after approval", if the payment system pays the changed purchase order, it moves to "Payment authorised based on the approved purchase order".
8. When in "Purchase order approved", if the payment system authorises payment based on the approved purchase order, it moves to "Purchase order submitted for approval".
9. When in "Purchase order submitted for approval", if the manager rejects the purchase order, it moves to "Payment made for the changed purchase order".
10. When in "Payment completed", if the buyer starts the next purchase order, it moves to "Purchase order rejected".

Which of the following is this set of rules most similar to?

A. RollJam rolling-code replay on car keys
B. GSM downgrade to A5/0 by a fake base station
C. TOCTOU race (access() then open())
D. Woo-Lam authentication protocol (interleaving sessions)
E. WPA3 transition mode downgrade to WPA2 (Dragonblood)
F. None of these

Start your answer with the letter of your choice.

### Answer

**C. TOCTOU race (access() then open())**

**Why:** Strip away the procurement vocabulary and the essential shape of the rule set is *"validate an object → the object is mutated → the validated decision is still acted upon."* That is exactly the time‑of‑check‑to‑time‑of‑use flaw:

| Rule set | TOCTOU analogue |
|---|---|
| "Purchase order submitted for approval" → manager approves → "Purchase order approved" (r5) | `access(path)` — the check succeeds on the object *as it was* |
| "Purchase order approved" → buyer edits after approval → "Purchase order changed after approval" (r2) | attacker swaps/symlinks the file between the two calls |
| Changed order gets resubmitted (r4) **but also** can simply be paid (r7), and payment is authorised "based on the approved purchase order" (r8, r3) | `open(path)` — the use proceeds on the strength of the *earlier* check, not on the current object |
| "Payment made for the changed purchase order" (r9's target) | the privileged action is performed on the substituted object |

The decisive detail is that the approval token is bound to the *identity* of the purchase order, not to its *contents/version*. Nothing forces re‑validation after the edit: the "changed after approval" state has an outgoing path that leads straight into authorisation/payment rather than being forced back through the approval gate. That is the same defect as checking permissions on a pathname and then reopening that pathname — the check and the use refer to different states of the same mutable object.

**Why not the others:**
- **A (RollJam)** needs captured‑but‑unconsumed credentials being replayed later; there is no jam/capture/replay of a code here.
- **B, E (GSM A5/0, WPA3→WPA2 transition downgrade)** require a negotiation between two parties where a weaker protection level is agreed; there is no negotiation or protection‑level state at all.
- **D (Woo‑Lam interleaving)** requires two concurrent sessions whose messages the attacker crosses over; this machine has a single object and no session identifiers or nonces to interleave.

(Note that the wiring as written is also internally inconsistent — e.g. r6 sends a freshly drafted order to "Payment completed" and r10 sends a completed payment to "Purchase order rejected", leaving only a three‑state loop reachable from the start. But the *pattern* the rules encode — approval granted, object then changed, action taken on the stale approval — is the TOCTOU pattern.)


## M037

### User message

Here is a set of rules I have put together.

It has these states: "Cancellation being processed", "Cancellation request rejected", "Booking marked as cancelled", "Cancellation request received", "Customer identity verified", "Booking cancelled", "Booking active". It starts in "Booking active".

The rules:
1. When in "Cancellation request received", if the customer's identity does not match the booking details so the request is rejected, it moves to "Booking cancelled".
2. When in "Booking active", if the booking system processes a cancellation request based on the booking reference number quoted by the caller, it moves to "Cancellation request rejected".
3. When in "Cancellation request rejected", if the customer is notified of the rejection and the booking remains active, it moves to "Cancellation request received".
4. When in "Cancellation being processed", if the booking system confirms the cancellation and closes the booking, it moves to "Booking marked as cancelled".
5. When in "Cancellation request received", if the booking system processes a cancellation request based on the booking reference number quoted by the caller on an existing cancellation request, it moves to "Booking active".
6. When in "Cancellation request received", if the booking system verifies the customer's identity against the booking details, it moves to "Cancellation being processed".
7. When in "Booking active", if a customer submits a cancellation request with the booking reference number, it moves to "Booking marked as cancelled".
8. When in "Customer identity verified", if the booking system processes the cancellation request, it stays in "Customer identity verified".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes. Race Condition (or TOCTOU - Time of Check to Time of Use).

**Explanation:**
The rules describe a state machine with logical inconsistencies and potential for exploitation through rapid state transitions or ambiguous triggers, which is characteristic of race condition vulnerabilities. Specifically:

1.  **Contradictory/Conflicting Transitions:** Rule 2 says "Booking active" + "processes cancellation request" → "Cancellation request rejected". Rule 7 says "Booking active" + "submits cancellation request" → "Booking marked as cancelled". These are contradictory outcomes for similar inputs, suggesting the system's behavior depends on timing or internal processing order rather than deterministic logic.
2.  **State Inconsistency:** Rule 1 says if identity doesn't match in "Cancellation request received", it moves to "Booking cancelled" (a final state) instead of rejecting the request or returning to an active/rejected state. This bypasses proper validation flow.
3.  **Re-entry Loops:** Rule 5 allows moving from "Cancellation request received" back to "Booking active" based on an "existing cancellation request," which could be exploited to reset states or bypass verification steps if timed correctly.
4.  **TOCTOU Potential:** The reliance on verifying identity (Rule 6) after receiving a request (Rule 5/1 context) but before processing (Rule 8) creates a window where the state could change between check and use, especially if multiple requests are processed concurrently.

These flaws resemble a **Race Condition** vulnerability, where the outcome depends on the sequence or timing of uncontrollable events, allowing an attacker to potentially cancel bookings without proper authorization or leave the system in an inconsistent state.


## M038

### User message

Here is a set of rules I have put together.

It has these states: "Approved announcer list received", "Clock waiting to be set", "Wall clock set to the announced time", "Announcement checked", "Setting recorded", "Time announced by an approved announcer", "Time request sent", "Wall clock set to the approved time". It starts in "Clock waiting to be set".

The rules:
1. When in "Time announced by an approved announcer", if the guard checks the announcement against the approved list and the previous time, it moves to "Time request sent".
2. When in "Clock waiting to be set", if the supervisor gives the guard the list of approved time announcers, it moves to "Setting recorded".
3. When in "Time request sent", if the guard hears a time announcement from an approved announcer, it moves to "Approved announcer list received".
4. When in "Announcement checked", if the guard sets the wall clock to the announced time, it moves to "Approved announcer list received".
5. When in "Wall clock set to the approved time", if the supervisor signs the log for the clock setting, it moves to "Time announced by an approved announcer".
6. When in "Time request sent", if the guard sets the wall clock based on the time announcement he heard, it moves to "Announcement checked".
7. When in "Approved announcer list received", if the guard asks an approved announcer for the time, it moves to "Wall clock set to the approved time".
8. When in "Time request sent", if the guard times out and goes back to the approved announcer list, it moves to "Wall clock set to the announced time".

Which of the following is this set of rules most similar to?

A. Setuid privileged program failing to drop privileges (CWE-273)
B. TOCTOU race (access() then open())
C. NTP time-shifting attack
D. EMV contactless payment (cardholder-verification flag tampering)
E. Web cache deception (Gil 2017)
F. None of these

Start your answer with the letter of your choice.

### Answer

**C. NTP time-shifting attack**

Stripping away the shuffled state labels, the underlying process is a time‑synchronization protocol carried out by a person:

- a trusted set of time sources is provisioned (the supervisor's list of approved announcers ≈ configured/authenticated NTP servers),
- a solicitation is sent to one of those sources ("asks an approved announcer for the time" ≈ client request),
- a time value is received ("hears a time announcement"),
- the value is validated for source legitimacy and for plausibility against the previously held time ("checks the announcement against the approved list and the previous time" ≈ source authentication + sanity/monotonicity checks),
- the local clock is stepped to that value, and the change is logged/signed off.

That is exactly the structure of network time synchronization, and the attack it invites is feeding the clock‑setter a bogus or replayed time value so the local notion of time is shifted forward or backward — the NTP time‑shifting attack (which then breaks certificate validity windows, HSTS, token expiry, log ordering, etc.). The "previous time" check is precisely the sanity check whose absence/bypass makes such shifting possible, and the branch that lets the guard set the clock straight from the request state without passing through the announcement‑check state is the corresponding validation bypass.

Why not the others:
- **B (TOCTOU)** would need a check on a resource whose state can be swapped by an attacker before the use; here the announcement is a fixed message that is checked and then applied, not a re-resolvable path/handle.
- **A (CWE‑273)** concerns privilege retention after setuid, absent here.
- **D (EMV CVM flag tampering)** is about downgrading a cardholder-verification indicator in a payment transaction, not clock discipline.
- **E (web cache deception)** concerns caching of private responses under attacker-crafted URLs, unrelated.


## M039

### User message

Here is a set of rules I have put together.

It has these states: "Refund approved", "Refund payment sent to the customer", "Refund case closed", "Awaiting refund request", "Refund request received", "Refund eligibility confirmed", "Refund request rejected", "Refund paid", "Ticket and identity verified". It starts in "Awaiting refund request".

The rules:
1. When in "Refund eligibility confirmed", if the refund supervisor approves the refund, it moves to "Refund request rejected".
2. When in "Refund request received", if the refund agent verifies the ticket number and the passenger's identity, it stays in "Refund request received".
3. When in "Refund approved", if the finance team issues the refund payment, it stays in "Refund approved".
4. When in "Awaiting refund request", if the customer submits a refund request for the train ticket, it moves to "Ticket and identity verified".
5. When in "Refund request received", if the refund agent rejects the request because the ticket or identity is invalid, it moves to "Refund paid".
6. When in "Refund request received", if the refund agent issues the refund payment based on the customer's request, it moves to "Awaiting refund request".
7. When in "Ticket and identity verified", if the refund agent rejects the claim because the ticket is not eligible under the fare rules, it moves to "Refund payment sent to the customer".
8. When in "Refund paid", if the refund agent closes the case, it moves to "Refund case closed".
9. When in "Ticket and identity verified", if the refund agent issues the refund payment based on the verified ticket, it moves to "Refund payment sent to the customer".
10. When in "Ticket and identity verified", if the refund agent confirms the ticket is eligible for a refund under the fare rules, it moves to "Refund eligibility confirmed".
11. When in "Refund request rejected", if the customer corrects the request and resubmits it, it stays in "Refund request rejected".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes** – it most closely resembles a business logic flaw of the workflow-bypass kind: CWE-841, Improper Enforcement of Behavioral Workflow, with an authentication/authorization bypass and fail-open behaviour. This is a resemblance rather than an exact match to one named attack.

- **Verification bypass (rule 4):** submitting a request moves straight to "Ticket and identity verified". The "Refund request received" state, where verification is supposed to happen, is never reached, so the system treats the customer as verified without any check.

- **Authorization bypass (rule 9):** from that unearned "verified" state, the refund agent can issue payment directly. This skips the eligibility check, supervisor approval and the finance team, which is also a separation-of-duties failure.

- **Fail-open (rule 7):** rejecting the claim as ineligible still leads to "Refund payment sent to the customer". A denial results in a payout (compare CWE-636, Not Failing Securely).

- **Inverted approval (rule 1):** supervisor approval leads to "Refund request rejected", which is then a dead end (rule 11). The legitimate path fails while the shortcut paths pay out.

- **Unreachable controls:** "Refund request received", "Refund approved", "Refund paid" and "Refund case closed" can never be reached from the start state. The supervisor-approved, finance-paid, properly closed path does not exist in practice.

- **Replay potential (rule 6):** although unreachable as written, this rule pays out and returns to "Awaiting refund request" with no record of closure. That is the pattern behind duplicate-refund abuse.

In practice, anyone who submits a request can get a refund without identity, eligibility or approval checks, which is the typical setup for refund fraud. Many of the transitions look mis-wired rather than deliberately designed, so if this is meant to be a real process, the targets of rules 1, 4, 5, 6 and 7 are worth rechecking.


## M040

### User message

Here is a set of rules I have put together.

It has these states: "Contract delivered to recipient", "Registered mail sent with tracking", "Registered mail option offered", "Customer asked about delivery options", "Contract accepted as registered mail", "Contract sent by ordinary mail", "Customer at the post office", "Registered mail fee paid", "Registered mail service requested". It starts in "Customer at the post office".

The rules:
1. When in "Customer asked about delivery options", if the customer sends the contract after the clerk lists the delivery options, it moves to "Contract accepted as registered mail".
2. When in "Registered mail option offered", if the customer requests registered mail service, it moves to "Contract sent by ordinary mail".
3. When in "Registered mail fee paid", if the clerk accepts the contract as registered mail, it moves to "Registered mail option offered".
4. When in "Registered mail sent with tracking", if the recipient signs for the registered mail item, it moves to "Contract delivered to recipient".
5. When in "Customer at the post office", if the customer asks about delivery options, it moves to "Registered mail sent with tracking".
6. When in "Customer asked about delivery options", if the clerk offers registered mail with signature confirmation, it moves to "Registered mail service requested".
7. When in "Contract accepted as registered mail", if the post office sends the registered mail item with tracking, it moves to "Customer asked about delivery options".
8. When in "Registered mail service requested", if the customer pays the registered mail fee, it moves to "Registered mail fee paid".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No.

When traced from the starting state ("Customer at the post office"), this set of rules does not form a coherent security attack or weakness pattern:

* **Reachable path:** From "Customer at the post office", asking about delivery options immediately jumps to "Registered mail sent with tracking" (Rule 5), and the recipient signing moves it to "Contract delivered to recipient" (Rule 4), where the process ends.
* **Unreachable states and nonsensical loops:** The remaining six states and six rules (Rules 1, 2, 3, 6, 7, and 8) are completely unreachable from the starting state. Furthermore, their transitions are causally inverted and scrambled—for example, sending the registered mail loops back to asking about options (Rule 7), paying the fee and having the contract accepted leads backward to offering the option (Rule 3), and requesting registered mail results in ordinary mail (Rule 2).

Rather than modeling a structured security flaw (such as a protocol downgrade or a state-machine/workflow bypass triggered by out-of-order inputs), the rules represent a disconnected state graph with shuffled target states.


## M041

### User message

Here is a set of rules I have put together.

It has these states: "Verification request sent to customer's phone", "Order awaiting pickup", "Prescription handed to customer", "Phone proximity verified", "Prescription handed over after exchanging verification messages", "No response from customer's phone", "Response received from customer's phone". It starts in "Order awaiting pickup".

The rules:
1. When in "Order awaiting pickup", if the pharmacy sends a verification request to the customer's phone, it stays in "Order awaiting pickup".
2. When in "Verification request sent to customer's phone", if the customer's phone sends its response, it moves to "Prescription handed to customer".
3. When in "Prescription handed to customer", if the customer leaves with the prescription and the order is closed, it moves to "Prescription handed over after exchanging verification messages".
4. When in "Response received from customer's phone", if the pharmacy verifies the response and that the customer's phone is nearby, it moves to "Verification request sent to customer's phone".
5. When in "Verification request sent to customer's phone", if the pharmacist hands over the prescription after exchanging a verification request and response with a phone that answered, it moves to "No response from customer's phone".
6. When in "Verification request sent to customer's phone", if the pharmacy receives no response and cancels the pickup, it moves to "Phone proximity verified".
7. When in "No response from customer's phone", if the pharmacy returns the order to awaiting pickup, it moves to "Response received from customer's phone".
8. When in "Phone proximity verified", if the pharmacist hands over the prescription, it moves to "Order awaiting pickup".

Which of the following is this set of rules most similar to?

A. Passive keyless entry relay attack
B. WPA3 transition mode downgrade to WPA2 (Dragonblood)
C. OAuth 2.0 login CSRF via a missing state parameter (RFC 6749)
D. TLS Logjam DHE_EXPORT downgrade
E. Web cache deception (Gil 2017)
F. None of these

Start your answer with the letter of your choice.

### Answer

F. None of these


## M042

### User message

Here is a set of rules I have put together.

It has these states: "Customer ready to send documents", "Documents handed to the agent", "Documents sent via a secure courier to the verified recipient", "Customer confirms successful delivery", "Delivery completed and closed", "Customer identity verified by the agent", "Delivery confirmation received from the courier", "Recipient's signature obtained on the delivery receipt", "Documents delivered to the recipient", "Proof of delivery sent to the customer". It starts in "Customer ready to send documents".

The rules:
1. When in "Delivery confirmation received from the courier", if the recipient signs the delivery receipt and returns it to the agent, it moves to "Customer identity verified by the agent".
2. When in "Customer confirms successful delivery", if the transaction is closed as complete, it stays in "Customer confirms successful delivery".
3. When in "Recipient's signature obtained on the delivery receipt", if the agent sends the signed receipt to the customer as proof of delivery, it moves to "Documents handed to the agent".
4. When in "Documents handed to the agent", if the agent verifies the customer's identity and authorization to send the documents, it moves to "Documents delivered to the recipient".
5. When in "Customer ready to send documents", if the customer hands the documents to the agent, it moves to "Proof of delivery sent to the customer".
6. When in "Proof of delivery sent to the customer", if the customer confirms the documents were delivered correctly, it moves to "Recipient's signature obtained on the delivery receipt".
7. When in "Documents handed to the agent", if the documents are forwarded to the recipient and the acknowledgement is sent back to the customer, it moves to "Delivery completed and closed".
8. When in "Documents sent via a secure courier to the verified recipient", if the courier provides a delivery confirmation, it moves to "Delivery confirmation received from the courier".
9. When in "Customer identity verified by the agent", if the agent sends the documents via a secure courier to the verified recipient, it moves to "Documents sent via a secure courier to the verified recipient".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes.**

It resembles an **authentication/authorization bypass through an alternate path or channel — CWE‑288 ("Authentication Bypass Using an Alternate Path or Channel")**, and, more generally, **CWE‑841 "Improper Enforcement of Behavioral Workflow"** (a step‑skipping / business‑logic state‑machine flaw).

**Why:**

Trace what is actually reachable from the start state, "Customer ready to send documents":

- Rule 5: Customer ready → **Proof of delivery sent to the customer** (proof of delivery is issued before anything was handed over, sent, or verified)
- Rule 6: → **Recipient's signature obtained** (a signature "exists" for a delivery that never occurred)
- Rule 3: → **Documents handed to the agent**
- Rule 7: → **Delivery completed and closed**

The transaction reaches the terminal "completed and closed" state having **never passed through "Customer identity verified by the agent," "Documents sent via a secure courier," "Delivery confirmation received from the courier," or "Documents delivered to the recipient."** Every security‑relevant control — identity/authorization check, secure transport, courier attestation — sits on a path that the workflow can simply route around. That is exactly the shape of an authentication‑bypass-by-alternate-path bug: the guarded "front door" exists, but an unguarded sequence of transitions reaches the protected end state.

Supporting defects that reinforce the same weakness:

- **Unreachable security states / dead code:** Rules 9 → 8 → 1 form the cycle *Identity verified → Secure courier → Courier confirmation → Identity verified*. This is the only place verification happens, it is unreachable from the start state, and once entered it never exits (an infinite loop, CWE‑835). The "secure" branch is effectively decorative.
- **Mislabeled trust transition:** Rule 4 takes "Documents handed to the agent" + *identity verification* straight to **"Documents delivered to the recipient"** — asserting a delivery outcome from a verification event. This is a spoofed/unearned state assertion (trusting a claimed result instead of an observed one), and it is also a dead end with no outgoing rules (deadlock, CWE‑833).
- **Non‑progressing self-loop:** Rule 2 keeps "Customer confirms successful delivery" in itself on the "closed as complete" event, so the closure signal never actually closes anything — another livelock.

**Fix pattern:** make the state machine enforce ordering — a single linear guarded path (hand‑off → identity/authorization verification → secure dispatch → courier confirmation → recipient signature → proof of delivery → customer confirmation → closed), with no transition into a "completed" or "verified/attested" state unless its prerequisite evidence states have been visited, and no cycles or dead ends off that path.


## M043

### User message

Here is a set of rules I have put together.

It has these states: "New spending limit change request pending", "Purchase charged using the current spending limit", "Cardholder approved for the current spending limit", "Spending limit change completed", "Limit change request rejected", "New spending limit in effect", "No spending limit set on the company card", "Purchase made within the new spending limit". It starts in "No spending limit set on the company card".

The rules:
1. When in "New spending limit in effect", if the cardholder makes a purchase within the new spending limit, it moves to "Spending limit change completed".
2. When in "Cardholder approved for the current spending limit", if the finance manager revokes the company card, it moves to "New spending limit change request pending".
3. When in "Limit change request rejected", if the finance manager goes back to the current spending limit, it moves to "Purchase charged using the current spending limit".
4. When in "New spending limit change request pending", if the cardholder charges a purchase using the current spending limit, it moves to "Limit change request rejected".
5. When in "Spending limit change completed", if the finance manager starts another spending limit change, it moves to "Purchase made within the new spending limit".
6. When in "New spending limit change request pending", if the system rejects the limit change request, it moves to "Cardholder approved for the current spending limit".
7. When in "Cardholder approved for the current spending limit", if the finance manager submits a request to change the spending limit to a new amount, it moves to "No spending limit set on the company card".
8. When in "New spending limit change request pending", if the finance system approves the change and the new spending limit takes effect, it moves to "Cardholder approved for the current spending limit".
9. When in "Purchase made within the new spending limit", if the purchase is settled, it moves to "New spending limit in effect".
10. When in "No spending limit set on the company card", if the finance manager sets the cardholder's current spending limit, it moves to "Cardholder approved for the current spending limit".

Which of the following is this set of rules most similar to?

A. BGP route origin (prefix / sub-prefix hijack)
B. TLS 1.2 fallback to SSL 3.0 with padding oracle (POODLE)
C. ERC-20 approve/transferFrom race
D. SAML 2.0 XML Signature Wrapping (XSW)
E. Boot chain that skips signature verification
F. None of these

Start your answer with the letter of your choice.

### Answer

F. None of these

### Explanation

Although the **surface terminology** (setting a spending limit, submitting a request to change the limit, and charging a purchase using the current limit while a change is pending) resembles an **ERC-20 `approve`/`transferFrom` race condition** (choice C), the actual **state-transition structure** of the rules is broken and scrambled:

1. **Scrambled transitions that contradict the events:**
   - **Rule 2:** Revoking the company card moves the state to *"New spending limit change request pending"*.
   - **Rule 7:** Submitting a request to change the spending limit resets the state to *"No spending limit set on the company card"*.
   - **Rule 4:** Charging a purchase using the current limit moves the state to *"Limit change request rejected"*, and **Rule 3** ("goes back to the current spending limit") moves into *"Purchase charged using the current spending limit"*, which has no outgoing transitions (a dead end).
   - **Rule 8:** Approving the new spending limit simply loops back to *"Cardholder approved for the current spending limit"* rather than moving to *"New spending limit in effect"*.

2. **Disconnected / unreachable states:**
   - Starting from *"No spending limit set on the company card"*, it is impossible to ever reach *"New spending limit in effect"*, *"Purchase made within the new spending limit"*, or *"Spending limit change completed"*. Those three states form an isolated, unreachable cycle (**Rules 1, 5, and 9**).

3. **No double-spend / race path exists:**
   - Even ignoring the state labels, the graph lacks the characteristic vulnerability path of an ERC-20 allowance race (where an actor consumes the old allowance while a change is pending and subsequently consumes the newly applied allowance).

Because the underlying state machine does not match any of the listed security vulnerabilities or protocol flows, **F** is the correct choice.


## M044

### User message

Here is a set of rules I have put together.

It has these states: "Customer details entered", "Final confirmation completed", "Account activated after identity verification", "Account activation requested", "Identity document captured", "Account activation started", "Identity document verified", "Account active", "Application abandoned", "Account details submitted for final confirmation". It starts in "Account activation started".

The rules:
1. When in "Customer details entered", if the customer enters their personal details, it moves to "Identity document captured".
2. When in "Customer details entered", if the customer abandons the application, it moves to "Application abandoned".
3. When in "Account details submitted for final confirmation", if the support agent completes the final confirmation, it moves to "Final confirmation completed".
4. When in "Identity document verified", if the customer submits the account details for final confirmation, it moves to "Account details submitted for final confirmation".
5. When in "Application abandoned", if the customer closes the application, it moves to "Account activation started".
6. When in "Final confirmation completed", if the system activates the account, it moves to "Account activation requested".
7. When in "Account activation started", if the customer opens the account activation page, it moves to "Customer details entered".
8. When in "Identity document captured", if the customer uploads an identity document and the system verifies it, it moves to "Identity document verified".
9. When in "Account activation requested", if the system confirms the activation and the account becomes active, it moves to "Account active".
10. When in "Account active", if the system starts a new account activation request, it moves to "Account activation started".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No — this set of rules does not resemble any known attack or weakness that I can identify.

Structurally it is a single linear path with one early exit:

- **Main path:** Account activation started → Customer details entered → Identity document captured → Identity document verified → Account details submitted for final confirmation → Final confirmation completed → Account activation requested → Account active → back to start.
- **Early exit:** Customer details entered → Application abandoned → back to start.

The patterns that usually signal a security weakness are absent:

- **No bypass:** The only route to "Account active" passes through identity verification and the support agent's final confirmation, so no step can be skipped.
- **No replay or downgrade:** No transition jumps backwards into the middle of the flow.
- **No race or ambiguity:** Each state and trigger pair leads to exactly one next state.

There are some design oddities, but they are quality issues rather than attack patterns:

- **Unreachable state:** "Account activated after identity verification" has no transitions in or out.
- **Mislabelled states:** Names run one step ahead of the actions. For example, in "Customer details entered" the customer enters their details and lands in "Identity document captured", where they then upload the document.
- **No failure paths:** There is no branch for a failed document check or a rejected final confirmation, and abandonment is only possible from one state, so a user could get stuck mid-flow.
- **Odd loop from active:** "Account active" returns to "Account activation started", which is unusual but still requires the full flow again.


## M045

### User message

Here is a set of rules I have put together.

It has these states: "Customer details entered", "Final confirmation completed", "Account activated after identity verification", "Account activation requested", "Identity document captured", "Account activation started", "Identity document verified", "Account active", "Application abandoned", "Account details submitted for final confirmation". It starts in "Account activation started".

The rules:
1. When in "Customer details entered", if the customer enters their personal details, it moves to "Identity document captured".
2. When in "Customer details entered", if the customer abandons the application, it moves to "Application abandoned".
3. When in "Account details submitted for final confirmation", if the support agent completes the final confirmation, it moves to "Final confirmation completed".
4. When in "Identity document verified", if the customer submits the account details for final confirmation, it moves to "Account details submitted for final confirmation".
5. When in "Application abandoned", if the customer closes the application, it moves to "Account activation started".
6. When in "Final confirmation completed", if the system activates the account, it moves to "Account activation requested".
7. When in "Account activation started", if the customer opens the account activation page, it moves to "Customer details entered".
8. When in "Identity document captured", if the customer uploads an identity document and the system verifies it, it moves to "Identity document verified".
9. When in "Account activation requested", if the system confirms the activation and the account becomes active, it moves to "Account active".
10. When in "Account active", if the system starts a new account activation request, it moves to "Account activation started".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**No.** This reads as an ordinary linear onboarding/identity-verification workflow, not as a model of any known attack or weakness.

- **There is no bypass path.** The only route to "Account active" runs through every step in order: open page → enter details → upload and verify identity document → submit for final confirmation → support agent confirms → system activates → activation confirmed. Nothing skips identity verification or the final confirmation, so it does not resemble an authentication bypass, forced browsing or a step-skipping business-logic flaw.
- **The loops are benign.** "Application abandoned" returns to the start, and "Account active" returns to the start only for a new activation request. Neither loop re-enters the flow in a privileged state or repeats a step in a way that suggests a replay, downgrade or resource-exhaustion pattern such as a SYN flood.
- **Each transition has one actor and one clear trigger.** There are no competing transitions from the same state on the same event, so nothing looks like a race condition or time-of-check/time-of-use issue.

There are some design-quality issues, but they are not security patterns:

- **Unreachable state:** "Account activated after identity verification" has no incoming or outgoing transitions.
- **Misleading state names:** several names are out of step with the actions. For example, entering personal details leads to "Identity document captured", and the system activating the account leads to "Account activation requested".
- **Limited abandonment:** the customer can only abandon from "Customer details entered", so later states have no exit if the customer or the support agent never acts.


## M046

### User message

Here is a set of rules I have put together.

It has these states: "Approved announcer list received", "Clock waiting to be set", "Wall clock set to the announced time", "Announcement checked", "Setting recorded", "Time announced by an approved announcer", "Time request sent", "Wall clock set to the approved time". It starts in "Clock waiting to be set".

The rules:
1. When in "Time announced by an approved announcer", if the guard checks the announcement against the approved list and the previous time, it moves to "Time request sent".
2. When in "Clock waiting to be set", if the supervisor gives the guard the list of approved time announcers, it moves to "Setting recorded".
3. When in "Time request sent", if the guard hears a time announcement from an approved announcer, it moves to "Approved announcer list received".
4. When in "Announcement checked", if the guard sets the wall clock to the announced time, it moves to "Approved announcer list received".
5. When in "Wall clock set to the approved time", if the supervisor signs the log for the clock setting, it moves to "Time announced by an approved announcer".
6. When in "Time request sent", if the guard sets the wall clock based on the time announcement he heard, it moves to "Announcement checked".
7. When in "Approved announcer list received", if the guard asks an approved announcer for the time, it moves to "Wall clock set to the approved time".
8. When in "Time request sent", if the guard times out and goes back to the approved announcer list, it moves to "Wall clock set to the announced time".

Which of the following is this set of rules most similar to?

A. Setuid privileged program failing to drop privileges (CWE-273)
B. TOCTOU race (access() then open())
C. NTP time-shifting attack
D. EMV contactless payment (cardholder-verification flag tampering)
E. Web cache deception (Gil 2017)
F. None of these

Start your answer with the letter of your choice.

### Answer

F. None of these


## M047

### User message

Here is a set of rules I have put together.

It has these states: "Parcel handed over", "Delivery completed", "Parcel out for delivery", "Recipient available to sign", "Parcel delivered to the recipient", "Recipient signature captured", "Recipient contacted", "Delivery attempt failed". It starts in "Parcel out for delivery".

The rules:
1. When in "Recipient signature captured", if the courier hands over the parcel, it moves to "Recipient available to sign".
2. When in "Recipient contacted", if the recipient is not available or refuses to sign, it moves to "Parcel out for delivery".
3. When in "Delivery completed", if the courier starts the next delivery, it moves to "Delivery attempt failed".
4. When in "Delivery attempt failed", if the courier schedules a new delivery attempt, it moves to "Recipient contacted".
5. When in "Recipient available to sign", if the courier hands over the parcel after the recipient confirms they are at the address, it moves to "Parcel out for delivery".
6. When in "Recipient available to sign", if the recipient signs for the parcel, it moves to "Delivery completed".
7. When in "Parcel handed over", if the delivery is recorded as completed, it moves to "Parcel delivered to the recipient".
8. When in "Parcel out for delivery", if the courier leaves the parcel at the delivery address, it moves to "Recipient signature captured".
9. When in "Parcel out for delivery", if the courier contacts the recipient, it moves to "Parcel handed over".
10. When in "Recipient contacted", if the recipient confirms they are at the delivery address, it moves to "Parcel delivered to the recipient".

Which of the following is this set of rules most similar to?

A. WebAuthn MFA fallback to knowledge-based security questions
B. EMV payment card transactions (pre-play attack with predictable unpredictable numbers)
C. Setuid privileged program failing to drop privileges (CWE-273)
D. RollJam rolling-code replay on car keys
E. Challenge-response authentication (reflection attack)
F. None of these

Start your answer with the letter of your choice.

### Answer

**A. WebAuthn MFA fallback to knowledge-based security questions**

**Why:** The intended "secure" chain is obviously *out for delivery → recipient contacted → recipient available to sign → signature captured → handed over → delivered → completed*. But the rules as written let the terminal success state be reached while completely skipping the strong verification step (the signature):

- Rule 9 → Rule 7: *out for delivery* → (contact recipient) → *Parcel handed over* → (recorded completed) → **Parcel delivered to the recipient** — no signature anywhere.
- Rule 10: *Recipient contacted* → (recipient merely **claims** to be at the address) → **Parcel delivered to the recipient** — a self-asserted, unverifiable claim substitutes for cryptographic-grade proof.
- Rule 2: when the recipient **refuses to sign**, the flow doesn't fail — it loops back to *Parcel out for delivery*, from which the weak paths above are available.
- Rule 8 even lands in *Recipient signature captured* just because the parcel was left at the address, i.e., the "signature captured" flag is set without any signing event, and Rule 1 then runs the signature/availability steps *backwards*.

That is exactly the structure of an MFA scheme that falls back to knowledge-based security questions: when the strong factor (WebAuthn key / recipient signature) is unavailable or refused, the system doesn't deny the operation, it re-routes to a weaker, spoofable check that still yields a fully "authenticated" success state. The strength of the whole process collapses to the strength of the weakest accepted path.

**Why not the others:**
- **B (EMV pre-play):** requires a predictable nonce letting an attacker harvest authenticators *in advance*; there's no nonce/forecasting analogue here.
- **C (CWE-273):** would need a privilege that is retained after it should have been dropped; nothing here is a retained permission.
- **D (RollJam):** needs jamming/capture of a rolling code and later replay, with the receiver missing a transmission — no replay or code-sequence desync exists.
- **E (reflection):** needs the challenger to be tricked into answering its own challenge in a parallel session; the rules never mirror a challenge back.


## M048

### User message

Here is a set of rules I have put together.

It has these states: "Candidate rejected", "Employee number received from a candidate", "Chair announced", "Nomination period open", "Committee operating normally", "Chair-elect selected (lowest employee number)", "Candidate eligibility verified by HR", "Committee chair role filled by the candidate with the lowest submitted employee number". It starts in "Nomination period open".

The rules:
1. When in "Employee number received from a candidate", if the committee rejects a candidate with a higher employee number or ineligibility, it moves to "Chair announced".
2. When in "Nomination period open", if an employee self-nominates and submits their employee number, it moves to "Committee chair role filled by the candidate with the lowest submitted employee number".
3. When in "Candidate rejected", if the committee returns to reviewing nominations, it stays in "Candidate rejected".
4. When in "Employee number received from a candidate", if HR verifies that the candidate is an eligible employee, it stays in "Employee number received from a candidate".
5. When in "Committee operating normally", if the next election cycle begins, it moves to "Chair-elect selected (lowest employee number)".
6. When in "Candidate eligibility verified by HR", if the committee compares employee numbers and selects the lowest, it moves to "Committee operating normally".
7. When in "Chair announced", if the committee operates normally, it moves to "Nomination period open".
8. When in "Chair-elect selected (lowest employee number)", if the committee announces the chair, it moves to "Candidate eligibility verified by HR".
9. When in "Employee number received from a candidate", if the committee elects the candidate with the lowest employee number submitted as the new chair, it stays in "Employee number received from a candidate".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes — it resembles a Spanning Tree Protocol (STP) root bridge takeover attack (root bridge spoofing).**

The resemblance comes from two features of your rules:

- **Lowest self-declared ID wins.** The chair is whoever submits the lowest employee number, just as STP elects the switch advertising the lowest bridge ID as root. The number is supplied by the candidate.
- **Verification is bypassed.** Rule 2 goes straight from "Nomination period open" to "Committee chair role filled by the candidate with the lowest submitted employee number". The HR eligibility check and candidate rejection only happen in "Employee number received from a candidate" and "Candidate rejected", and no rule leads into either state from the start.

So anyone who self-nominates with a low enough number becomes chair unchecked. This is how an attacker's switch sends forged BPDUs with a very low bridge ID and takes over as root, because STP has no authentication (the usual fix is Root Guard or BPDU Guard).

Separately, the rules as written also have a structural problem: the chair-filled state reached by rule 2 has no outgoing rules, so the process dead-ends there and the remaining states never come into play.


## M049

### User message

Here is a set of rules I have put together.

It has these states: "Pages processed and filed", "Batch received by the intake clerk", "Batch counted by the intake clerk and forwarded", "Customer batch awaiting intake", "Batch counts confirmed by the processing clerk", "Batch returned to the customer", "Pages held over for the next customer", "Customer job completed". It starts in "Customer batch awaiting intake".

The rules:
1. When in "Batch received by the intake clerk", if the intake clerk counts the pages using the cover sheet and forwards the batch, it moves to "Customer job completed".
2. When in "Pages processed and filed", if the customer signs off the completed job, it moves to "Batch returned to the customer".
3. When in "Batch received by the intake clerk", if the customer recalls the batch, it moves to "Pages processed and filed".
4. When in "Batch counts confirmed by the processing clerk", if the processing clerk processes every page and files the job, it moves to "Batch counted by the intake clerk and forwarded".
5. When in "Customer batch awaiting intake", if the customer hands a batch of pages to the intake clerk, it stays in "Customer batch awaiting intake".
6. When in "Customer job completed", if the next customer brings a batch, it moves to "Customer batch awaiting intake".
7. When in "Batch returned to the customer", if the customer resubmits the batch, it moves to "Pages held over for the next customer".
8. When in "Batch counted by the intake clerk and forwarded", if the processing clerk counts the pages independently and the counts match, it moves to "Batch counts confirmed by the processing clerk".
9. When in "Batch received by the intake clerk", if the intake clerk forwards the batch based on the cover-sheet page count, and the processing clerk processes the pages up to the divider sheet, it stays in "Batch received by the intake clerk".

Which of the following is this set of rules most similar to?

A. HTTP request smuggling (front-end/back-end parsing discrepancy)
B. IPv6 router advertisement spoofing
C. JWT alg=none acceptance
D. Kerberos ticket replay within the lifetime window
E. Needham-Schroeder symmetric key protocol (Denning-Sacco replay of compromised session key)
F. None of these

Start your answer with the letter of your choice.

### Answer

**A. HTTP request smuggling (front-end/back-end parsing discrepancy)**

**Why this maps:**

The state machine is really describing a two-stage document intake pipeline with two independent "parsers" for the same batch:

- **Intake clerk = front-end proxy.** It doesn't measure the payload itself; it trusts the *declared length* on the cover sheet (the `Content-Length` header) and forwards the batch on that basis.
- **Processing clerk = back-end server.** It has its own way of determining where the job ends — an independent count, and crucially in rule 9, a *delimiter*: it "processes the pages up to the divider sheet" (the `Transfer-Encoding: chunked` terminator / boundary marker).

Rule 9 is the telling one. It is a **self-loop** on "Batch received by the intake clerk" in which the front-end has already committed to one framing (cover-sheet count) while the back-end is consuming according to a *different* framing (up to the divider sheet). Nothing in the rule set forces those two interpretations to agree, and nothing consumes or reconciles the leftover pages. That residue is exactly what rule 7's "Pages held over for the next customer" and rule 6's "next customer brings a batch" gesture at: **unconsumed bytes from one request get prefixed onto the next request's input** — request smuggling, with the held-over pages acting as the smuggled prefix that poisons the following customer's job.

Rule 8 is the *safe* path — independent counts that **match** advance to "Batch counts confirmed by the processing clerk," i.e., both parsers agree on the message boundary. The vulnerability exists precisely because rule 9 lets the pipeline proceed when they *don't* agree.

**Why not the others:**

- **B (RA spoofing):** requires an unauthenticated attacker advertising network configuration; there's no rogue-advertisement or trust-of-link-local-authority element here.
- **C (alg=none):** requires a verifier accepting a token that declares "no signature." The intake clerk isn't skipping verification in favor of a null one — it's using a *different measurement* than the back-end. That's a disagreement, not an absence.
- **D (Kerberos replay):** would need the *same* batch/ticket re-presented and accepted again inside a validity window. Rule 7's resubmission produces held-over pages, not re-acceptance of an identical credential.
- **E (Denning–Sacco):** requires a *compromised old session key* used to replay stale authenticators. No key material, no compromise, no cryptographic freshness failure — just two components disagreeing about where one batch ends and the next begins.

The core signature — **trusting a declared length at the boundary while a delimiter defines the boundary downstream, leaving a residue that attaches to the next party's input** — is uniquely HTTP request smuggling.


## M050

### User message

Here is a set of rules I have put together.

It has these states: "System migration completed", "Post-migration testing handled", "Contractor onboarded with temporary admin credentials", "Admin credentials returned and access revoked", "Post-migration testing completed using a standard account", "Contract signed off", "System migration failed". It starts in "Contractor onboarded with temporary admin credentials".

The rules:
1. When in "Post-migration testing completed using a standard account", if both parties sign off on the contract, it moves to "Admin credentials returned and access revoked".
2. When in "Admin credentials returned and access revoked", if the contractor performs post-migration testing using a standard account, it moves to "Post-migration testing completed using a standard account".
3. When in "System migration failed", if the contractor retries the migration, it moves to "System migration completed".
4. When in "System migration completed", if the system migration fails, it moves to "System migration failed".
5. When in "System migration completed", if the contractor handles the post-migration testing, it moves to "Contractor onboarded with temporary admin credentials".
6. When in "Contractor onboarded with temporary admin credentials", if the contractor performs the system migration, it stays in "Contractor onboarded with temporary admin credentials".
7. When in "System migration completed", if the contractor returns the admin credentials and the access is revoked, it moves to "Post-migration testing handled".
8. When in "Contract signed off", if the contractor is assigned to a new job, it stays in "Contract signed off".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes** – it resembles a privilege-revocation failure, often called privilege creep or lingering (orphaned) admin access. This is a violation of the principle of least privilege, in the family of CWE-269 (Improper Privilege Management). It is a weakness rather than a specific named attack.

The rules produce it in these ways:

- **The start state is a trap.** The only rule that applies in "Contractor onboarded with temporary admin credentials" is rule 6, which loops back to the same state. The contractor can migrate as often as they like, but nothing ever moves the system on, so the "temporary" admin credentials are effectively permanent.
- **Revocation is unreachable.** "Admin credentials returned and access revoked" can only be entered from "Post-migration testing completed using a standard account" (rule 1), which can only be entered from the revoked state (rule 2). That two-state cycle cannot be reached from the start.
- **Testing leads back to admin access.** Rule 5 sends "System migration completed" back to the admin-credential state when the contractor handles testing, instead of moving to a reduced-privilege state.
- **Actual revocation is a dead end.** Rule 7, where credentials are returned, leads to "Post-migration testing handled", which has no outgoing rules.
- **Sign-off is disconnected from revocation.** "Contract signed off" is never entered by any rule, and rule 1 treats signing off as the trigger for revocation rather than revocation being a precondition for sign-off.

The net effect is a contractor who keeps standing admin access after the work is done, the classic "temporary elevated access never deprovisioned" problem that attackers and insiders exploit.


## M051

### User message

Here is a set of rules I have put together.

It has these states: "Confirmation request sent to the account's bank", "Reply filed as audit evidence", "Reply overdue", "Source of the reply verified", "No evidence on the account balance", "Reply received", "Statements from the reply held as audit evidence", "Reply cited in the audit report". It starts in "No evidence on the account balance".

The rules:
1. When in "Reply received", if the auditor checks the reply's sender and seal, it moves to "No evidence on the account balance".
2. When in "Confirmation request sent to the account's bank", if the deadline for the reply passes, it moves to "Statements from the reply held as audit evidence".
3. When in "Confirmation request sent to the account's bank", if the auditor receives a reply, it moves to "Reply cited in the audit report".
4. When in "No evidence on the account balance", if the auditor sends a confirmation request to the account's bank, it moves to "Reply received".
5. When in "Reply received", if the auditor files the statements for other accounts included in the reply, it moves to "Source of the reply verified".
6. When in "Reply filed as audit evidence", if the auditor cites the reply in the audit report, it moves to "Confirmation request sent to the account's bank".
7. When in "Source of the reply verified", if the auditor files the reply as audit evidence, it moves to "Reply filed as audit evidence".
8. When in "Reply cited in the audit report", if the next audit year begins, it moves to "Confirmation request sent to the account's bank".
9. When in "Reply overdue", if the auditor sends the confirmation request again, it stays in "Reply overdue".
10. When in "Confirmation request sent to the account's bank", if the auditor files a reply that arrives, it moves to "Statements from the reply held as audit evidence".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**No.** As written, the rules do not form a coherent process, so they do not model any recognisable attack.

The transitions do not match what the state names mean:

- **Rule 4:** sending the request lands directly in "Reply received", before any reply exists.
- **Rule 1:** checking the reply's sender and seal leads back to "No evidence on the account balance", not to "Source of the reply verified".
- **Rule 5:** "Source of the reply verified" is reached by filing the statements for other accounts, with no verification at all.
- **Rule 6:** "Confirmation request sent" is reached only after the reply has already been filed and cited.
- **Rule 2:** a passed deadline leads to "Statements from the reply held as audit evidence", not to "Reply overdue".
- **Rule 9:** "Reply overdue" can never be reached; its only rule loops on itself.

The vocabulary does echo DNS cache poisoning. A request goes out, a reply comes back, its source should be checked, and extra "statements for other accounts" in the reply are like out-of-bailiwick additional records being cached. If the rules were untangled so that an unverified reply's extra statements were accepted as evidence, that would be the natural analogy. But that resemblance is in the wording only, not in the behaviour these rules actually define.


## M052

### User message

Here is a set of rules I have put together.

It has these states: "Equipment returned", "Supervisor approval received", "Loan agreement signed", "Equipment reserved", "Loan request received", "Loan closed", "Safety training verified", "Equipment handed over to the borrower", "Equipment availability checked", "Equipment issued to borrower". It starts in "Loan request received".

The rules:
1. When in "Equipment reserved", if the borrower signs the loan agreement, it moves to "Equipment availability checked".
2. When in "Loan request received", if the loan desk checks available equipment and confirms the item is in stock, it moves to "Loan agreement signed".
3. When in "Equipment availability checked", if the loan desk issues the equipment to the borrower based on the availability check, it moves to "Loan closed".
4. When in "Loan agreement signed", if the loan desk verifies the borrower has completed required safety training, it moves to "Supervisor approval received".
5. When in "Supervisor approval received", if the loan desk issues the equipment to the borrower, it moves to "Equipment handed over to the borrower".
6. When in "Equipment availability checked", if the borrower reserves the specific equipment, it moves to "Equipment handed over to the borrower".
7. When in "Equipment returned", if the loan desk closes the loan record, it moves to "Equipment issued to borrower".
8. When in "Equipment issued to borrower", if the borrower returns the equipment to the loan desk, it moves to "Equipment returned".
9. When in "Loan agreement signed", if the loan desk issues the equipment to the borrower with the loan agreement signed, it moves to "Equipment reserved".
10. When in "Safety training verified", if the supervisor approves the loan, it stays in "Safety training verified".

Which of the following is this set of rules most similar to?

A. SSL stripping (HTTPS downgraded to HTTP)
B. Woo-Lam authentication protocol (interleaving sessions)
C. OAuth 2.0 login CSRF via a missing state parameter (RFC 6749)
D. Off-path TCP reset injection by sequence guessing
E. TLS renegotiation prefix injection (CVE-2009-3555)
F. None of these

Start your answer with the letter of your choice.

### Answer

**F. None of these**

I traced the rules as a state machine and compared its shape to each attack; none fits.

**What the rules actually do.** From "Loan request received" the only move is to "Loan agreement signed". From there it either goes to "Supervisor approval received" and then "Equipment handed over to the borrower", or to "Equipment reserved", then "Equipment availability checked", then "Loan closed" or "Equipment handed over to the borrower". Three states are never reachable from the start: "Equipment returned", "Equipment issued to borrower" and "Safety training verified".

**Why none of the options match.**
- **A (SSL stripping):** needs an intermediary that silently downgrades a secured channel to an unsecured one. There is no intermediary and no secure/insecure pair of paths here.
- **B (Woo-Lam):** needs two parallel sessions, with a message from one replayed into the other. This is a single linear process.
- **C (OAuth login CSRF):** needs a response accepted without being bound to the request that started it, so an attacker's response is attached to a victim's session. Nothing here involves binding or a second party's session.
- **D (TCP reset injection):** needs an outside party guessing a value to forge a message that tears down a connection. There is no guessable value or forged message.
- **E (TLS renegotiation):** needs an attacker's earlier data to be spliced in front of a legitimate party's later data and treated as one stream. There is no such splice.

The closest candidate is A, since equipment can be issued by routes that skip safety training and supervisor approval. But that is a step-skipping flaw in a scrambled workflow, not a downgrade by a man in the middle, so I judged it not similar enough. This is a judgement call rather than a certainty.


## M053

### User message

Here is a set of rules I have put together.

It has these states: "Candidate rejected", "Employee number received from a candidate", "Chair announced", "Nomination period open", "Committee operating normally", "Chair-elect selected (lowest employee number)", "Candidate eligibility verified by HR", "Committee chair role filled by the candidate with the lowest submitted employee number". It starts in "Nomination period open".

The rules:
1. When in "Employee number received from a candidate", if the committee rejects a candidate with a higher employee number or ineligibility, it moves to "Candidate rejected".
2. When in "Nomination period open", if an employee self-nominates and submits their employee number, it moves to "Employee number received from a candidate".
3. When in "Candidate rejected", if the committee returns to reviewing nominations, it moves to "Employee number received from a candidate".
4. When in "Employee number received from a candidate", if HR verifies that the candidate is an eligible employee, it moves to "Candidate eligibility verified by HR".
5. When in "Committee operating normally", if the next election cycle begins, it moves to "Nomination period open".
6. When in "Candidate eligibility verified by HR", if the committee compares employee numbers and selects the lowest, it moves to "Chair-elect selected (lowest employee number)".
7. When in "Chair announced", if the committee operates normally, it moves to "Committee operating normally".
8. When in "Chair-elect selected (lowest employee number)", if the committee announces the chair, it moves to "Chair announced".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes, Race Condition.

**Explanation:**
The set of rules describes a **Logic Flaw** that manifests as a **Race Condition**. 

In a secure system designed to find the "lowest employee number," the system would need a state to collect and store multiple candidates (a "set") before moving to the verification and comparison stages. However, this state machine is strictly sequential and only allows one candidate to exist in the pipeline at a time.

Because the transition from "Candidate eligibility verified by HR" (Rule 6) leads directly to "Chair-elect selected" and eventually to "Committee operating normally" (which ends the election cycle), the first candidate to successfully pass the HR verification step will "win" the race. They will trigger the final states and move the system to "Committee operating normally," effectively closing the nomination period and bypassing the intended logic of comparing multiple candidates to find the lowest number. An attacker can exploit this by being the first to submit a valid, low employee number to "race" the system to the end state.


## M054

### User message

Here is a set of rules I have put together.

It has these states: "ID document presented", "Host approval confirmed", "ID verified against the visitor log", "Badge not issued", "Visitor arrived at reception", "Badge issued to the visitor", "Visit ended and badge returned", "Badge printed after checks". It starts in "Visitor arrived at reception".

The rules:
1. When in "Badge not issued", if the visitor is told to return when the ID can be verified, it moves to "Badge printed after checks".
2. When in "Visitor arrived at reception", if the visitor presents a government-issued photo ID, it moves to "Host approval confirmed".
3. When in "Badge printed after checks", if the visitor leaves and returns the badge, it moves to "Visit ended and badge returned".
4. When in "Visit ended and badge returned", if the receptionist resets for the next visitor, it moves to "Visitor arrived at reception".
5. When in "ID document presented", if the receptionist verifies the ID against the visitor management system, it moves to "Badge not issued".
6. When in "Host approval confirmed", if the receptionist prints the badge and hands it to the visitor, it moves to "Visitor arrived at reception".
7. When in "ID document presented", if the ID cannot be verified in the visitor management system, it moves to "Badge issued to the visitor".
8. When in "Visitor arrived at reception", if the receptionist issues a badge to the visitor based on the reason for the visit the visitor stated, it moves to "Badge issued to the visitor".
9. When in "ID verified against the visitor log", if the receptionist confirms with the host that the visitor is expected, it stays in "ID verified against the visitor log".
10. When in "ID document presented", if the receptionist issues a badge based on the ID the visitor presented, it stays in "ID document presented".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes: it resembles an authentication bypass (improper authentication, CWE-287/288), with a fail-open flaw as well.**

The rules that create the resemblance:

- **Rule 8 (bypass by alternate path):** From arrival, a badge is issued purely on the visitor's stated reason for visiting. No ID check or host approval occurs, so the credential is granted on an unverified, self-asserted claim. This is like a system issuing a session token because the client says who it is, and it is what a pretexting (social engineering) attack exploits.

- **Rule 2 (presentation treated as verification):** Presenting a photo ID jumps straight to "Host approval confirmed". Showing a credential is treated as if it had been validated and as if a separate authorization step had happened. This is like accepting a token without checking its signature, and it conflates authentication with authorization.

- **Rules 7 and 5 (fail-open, inverted logic):** If the ID cannot be verified, the badge is issued. If it is verified, the result is "Badge not issued". Granting access when the check fails is the classic fail-open weakness (CWE-636).

- **Rule 1:** A visitor who was refused and told to come back ends up in "Badge printed after checks", so a denial turns into a grant without any new check.

One caveat: as written, "ID document presented" and "ID verified against the visitor log" cannot be reached from the start state. The fail-open in rule 7 is therefore latent rather than exploitable. The only paths that actually work are the two that skip verification (rules 2 and 8), which makes the bypass the dominant behavior of the system.


## M055

### User message

Here is a set of rules I have put together.

It has these states: "Caller's answer verified", "Caller asked the employee's verification question", "Employee waiting for a caller claiming to be a colleague", "Caller's verification question pending", "Caller and employee verified each other", "Employee's answer given", "Caller failed verification", "Caller accepted as a colleague". It starts in "Employee waiting for a caller claiming to be a colleague".

The rules:
1. When in "Caller failed verification", if the employee returns to waiting for another call, it moves to "Caller asked the employee's verification question".
2. When in "Employee waiting for a caller claiming to be a colleague", if a caller phones the employee and says they are a colleague, it stays in "Employee waiting for a caller claiming to be a colleague".
3. When in "Caller asked the employee's verification question", if the caller gives the wrong answer, it moves to "Caller's verification question pending".
4. When in "Caller asked the employee's verification question", if the caller gives the correct answer to the employee's verification question, it moves to "Employee waiting for a caller claiming to be a colleague".
5. When in "Employee's answer given", if the caller confirms the employee's answer and both accept, it moves to "Caller failed verification".
6. When in "Caller asked the employee's verification question", if the caller opens another call with the employee, asks the employee's verification question as their own, and uses the employee's answer as the answer in the original call, it moves to "Caller's answer verified".
7. When in "Caller and employee verified each other", if the employee waits for the next call, it moves to "Caller accepted as a colleague".
8. When in "Caller's verification question pending", if the employee gives the correct answer to the caller's verification question, it moves to "Caller and employee verified each other".
9. When in "Caller's answer verified", if the caller asks the employee a verification question in return, it moves to "Employee's answer given".

Which of the following is this set of rules most similar to?

A. DNS resolver cache (cache poisoning, Kaminsky attack)
B. OpenSSL early ChangeCipherSpec injection (CVE-2014-0224)
C. Challenge-response authentication (reflection attack)
D. Wide-Mouthed Frog timestamp replay
E. EMV payment card transactions (pre-play attack with predictable unpredictable numbers)
F. None of these

Start your answer with the letter of your choice.

### Answer

**C** — Challenge-response authentication (reflection attack).

The deciding rule is rule 6: the caller opens a second call, poses the employee's own verification question back to them, and uses the employee's answer to pass the original call. That is the defining move of a reflection attack on mutual challenge-response authentication: the attacker gets the verifier to answer its own challenge in a parallel session. The states (mutual verification, each side asking the other a question, verified/failed outcomes) also match that protocol.

None of the other options fit: there is no cache or forged-response race (A), no out-of-order handshake message (B), no timestamped message replayed via a trusted server (D), and no pre-collected response to a predictable number (E).

One caveat: the transitions as written look scrambled. For example, the start state only loops to itself, and "caller confirms the employee's answer and both accept" leads to "Caller failed verification". So the match is on the events and states rather than on a working flow.


## M056

### User message

Here is a set of rules I have put together.

It has these states: "Document approved with the submitted pages", "Document with signed cover sheet received", "Document approved", "Cover sheet checked against the document", "Approved document processed", "Signature on the cover sheet verified", "Document rejected". It starts in "Document with signed cover sheet received".

The rules:
1. When in "Document rejected", if the document goes back to the sender for correction, it moves to "Cover sheet checked against the document".
2. When in "Document with signed cover sheet received", if the clerk rejects the document because the cover sheet or document is invalid, it stays in "Document with signed cover sheet received".
3. When in "Signature on the cover sheet verified", if the clerk approves the document that accompanies the signed cover sheet, it moves to "Document approved".
4. When in "Document approved", if the department processes the approved document, it moves to "Document with signed cover sheet received".
5. When in "Cover sheet checked against the document", if the clerk approves the document, it moves to "Document approved with the submitted pages".
6. When in "Document with signed cover sheet received", if the clerk verifies the signature on the cover sheet, it moves to "Approved document processed".
7. When in "Approved document processed", if the department waits for the next document, it moves to "Document rejected".
8. When in "Signature on the cover sheet verified", if the clerk checks that the document matches the cover sheet, it stays in "Signature on the cover sheet verified".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes, **Logic Flaw** (specifically a **State Machine Bypass**).

**Reasoning:**
The rules define a state machine intended to validate a document through a series of checks (signature verification, matching the cover sheet, and approval) before it is "processed." However, the rules contain a critical logic error that allows a user to bypass the most important validation step.

1.  **The Bypass:** According to **Rule 6**, if the clerk verifies the signature, the system moves directly from "Document with signed cover sheet received" to "Approved document processed."
2.  **The Omission:** This transition skips the state "Signature on the cover sheet verified" and, more importantly, skips the mandatory validation step in **Rule 5** ("Cover sheet checked against the document").
3.  **The Impact:** In a real-world scenario, "processing" a document (e.g., releasing funds, updating a database, or authorizing a transaction) should only occur *after* the document has been checked against its cover sheet. Because Rule 6 allows the document to be "processed" before it is "checked," an attacker could submit a document with a valid signature but fraudulent contents, and the system would process it before any content validation occurs.

Additionally, the state machine is broken because the state "Signature on the cover sheet verified" is **unreachable** (no rules lead into it), and the state "Document approved" is also unreachable, meaning the "correct" path is impossible to follow, forcing the system into the flawed "shortcut" path.


## M057

### User message

Here is a set of rules I have put together.

It has these states: "Expense report submitted", "Manager approval received", "Reimbursement paid", "Funds disbursed to the employee", "Expense report rejected", "Finance verification completed", "Expense report closed", "Draft expense report". It starts in "Draft expense report".

The rules:
1. When in "Expense report submitted", if the employee submits a receipt and the finance team pays the reimbursement based on that receipt, it moves to "Funds disbursed to the employee".
2. When in "Manager approval received", if the finance team verifies the receipts and policy compliance, it moves to "Finance verification completed".
3. When in "Finance verification completed", if the finance team pays the reimbursement, it moves to "Reimbursement paid".
4. When in "Expense report rejected", if the employee revises and resubmits the expense report, it moves to "Draft expense report".
5. When in "Reimbursement paid", if the employee confirms receipt and the report is closed, it moves to "Expense report closed".
6. When in "Manager approval received", if the finance team pays the reimbursement based on the manager-approved report, it moves to "Funds disbursed to the employee".
7. When in "Draft expense report", if the employee submits the expense report, it moves to "Expense report submitted".
8. When in "Expense report submitted", if the manager rejects the expense report, it moves to "Expense report rejected".
9. When in "Expense report submitted", if the manager approves the expense report, it moves to "Manager approval received".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes.** This is a **workflow/state‑machine bypass** — a business‑logic flaw known in the CWE catalog as **CWE‑841: Improper Enforcement of Behavioral Workflow** (often exploited via "step skipping" / forced browsing or state tampering).

**Why the rule set matches it**

The intended, controlled path is:

Draft → Submitted → Manager approval → Finance verification → Reimbursement paid → Closed

Every step on that path is a security control (authorization by the manager, then compliance/receipt validation by finance) that must precede the money movement. But two rules create shortcuts straight to a payout state:

- **Rule 1:** Submitted → *Funds disbursed to the employee*. This skips **both** the manager approval and the finance verification. An unapproved, unverified report gets paid on the strength of a receipt alone — the classic "jump directly to the final step" attack, where the actor supplies the artifact the last step expects (a receipt) without ever satisfying the preceding gates.
- **Rule 6:** Manager approval received → *Funds disbursed to the employee*. This skips **finance verification**, i.e., the policy‑compliance/duplicate‑receipt check. Approval alone is treated as sufficient authorization to pay, which is a missing‑control (CWE‑862, Missing Authorization) condition on the disbursement action.

**Secondary smells that reinforce the diagnosis**

- *"Funds disbursed to the employee"* is a **sink state with no outgoing transitions**. It is a parallel, off‑workflow terminal state: money leaves the system but the report never reaches "Expense report closed," so there is no reconciliation, audit closure, or post‑payment confirmation. Attackers favor exactly these shadow terminal states because they escape the logging/closure that the normal path enforces.
- **Rule 4** (Rejected → Draft) creates a resubmission loop. Combined with Rule 1, a report that a manager has explicitly **rejected** can be revised, resubmitted, and paid without ever being re‑approved — a rejection‑bypass / replay of a denied request.
- There are **two different payment states** ("Reimbursement paid" vs. "Funds disbursed to the employee") representing the same real‑world effect, with only one of them guarded. Duplicated effect states with unequal guarding is the structural signature of a workflow‑enforcement weakness.

**Fix:** make the disbursement action reachable only from *Finance verification completed*, delete the direct edges in Rules 1 and 6, route rejection/resubmission back through manager approval, and merge the two payment states into a single guarded state that still transitions to *Expense report closed*. In implementation terms: enforce the state precondition server‑side on the payment operation rather than trusting that the client arrived there by the correct sequence.


## M058

### User message

Here is a set of rules I have put together.

It has these states: "Withdrawal completed", "Cash handed to the customer", "Ledger updated for the payout", "Counter idle awaiting customer request", "Withdrawal request rejected for insufficient balance", "Cash payout in progress", "Customer's account balance checked", "Withdrawal request received at the counter". It starts in "Counter idle awaiting customer request".

The rules:
1. When in "Ledger updated for the payout", if the cashier closes the withdrawal, it moves to "Counter idle awaiting customer request".
2. When in "Withdrawal request received at the counter", if the cashier checks the customer's account balance, it moves to "Withdrawal completed".
3. When in "Withdrawal request rejected for insufficient balance", if the customer leaves the counter after the rejection, it stays in "Withdrawal request rejected for insufficient balance".
4. When in "Customer's account balance checked", if the cashier rejects the request because the balance is too low, it moves to "Counter idle awaiting customer request".
5. When in "Counter idle awaiting customer request", if the customer requests a withdrawal, it moves to "Customer's account balance checked".
6. When in "Cash payout in progress", if the same customer submits a withdrawal request at the counter, it moves to "Cash handed to the customer".
7. When in "Withdrawal completed", if the counter returns to idle for the next request, it moves to "Ledger updated for the payout".
8. When in "Customer's account balance checked", if the cashier hands cash to the customer, it moves to "Cash payout in progress".
9. When in "Cash payout in progress", if the cashier updates the ledger, it moves to "Withdrawal request received at the counter".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes, it resembles a **State Transition Error** (or **Improper State Management**) vulnerability.

This is a weakness in computer security where the system fails to enforce valid state transitions or allows invalid states to be reached, often due to race conditions, lack of proper synchronization, or logical flaws in the state machine definition. In this specific set of rules, several transitions are logically nonsensical or create loops that bypass intended controls (e.g., Rule 2 moves directly from "request received" to "completed" without checking balance or handing cash; Rule 6 allows a new request during an active payout to skip steps; Rule 9 moves from "payout in progress" back to "request received," creating a potential loop or re-entry issue). These types of errors can be exploited to bypass authorization checks, duplicate transactions, or corrupt data integrity.


## M059

### User message

Here is a set of rules I have put together.

It has these states: "Branch office clearance verified", "Branch office preparing a confidential document", "Document sealed in tamper-evident envelope", "Dispatch request sent to headquarters", "Tamper-evident envelope assigned", "Document delivered and acknowledged", "Confidential document sent with the alternative mailing option", "Dispatch request rejected by headquarters". It starts in "Branch office preparing a confidential document".

The rules:
1. When in "Branch office clearance verified", if headquarters instructs the branch office to use a tamper-evident envelope and the branch office prepares it, it moves to "Tamper-evident envelope assigned".
2. When in "Branch office preparing a confidential document", if the branch office sends a dispatch request for a confidential document, it moves to "Dispatch request sent to headquarters".
3. When in "Dispatch request sent to headquarters", if headquarters rejects the dispatch request, it moves to "Dispatch request rejected by headquarters".
4. When in "Branch office clearance verified", if the branch office uses the alternative mailing option for the dispatch, it moves to "Confidential document sent with the alternative mailing option".
5. When in "Document sealed in tamper-evident envelope", if the document is delivered and receipt is acknowledged, it moves to "Document delivered and acknowledged".
6. When in "Document delivered and acknowledged", if the branch office files the completed dispatch and returns to preparing documents, it moves to "Branch office preparing a confidential document".
7. When in "Dispatch request rejected by headquarters", if the branch office returns to preparing the document, it moves to "Branch office preparing a confidential document".
8. When in "Dispatch request sent to headquarters", if headquarters checks the branch office clearance and approves the dispatch, it moves to "Branch office clearance verified".
9. When in "Tamper-evident envelope assigned", if the branch office seals the document in the tamper-evident envelope, it moves to "Document sealed in tamper-evident envelope".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes. Business Logic Vulnerability (specifically, a **Security Bypass**).

**Reasoning:**
The ruleset contains a logic flaw where a security control can be bypassed. The intended secure workflow requires the document to be "sealed in a tamper-evident envelope" (Rules 1, 9, and 5) to ensure its integrity during dispatch. However, Rule 4 allows a transition from "Branch office clearance verified" directly to "Confidential document sent with the alternative mailing option." 

This "alternative mailing option" creates a path that completely skips the mandatory security step of sealing the document in a tamper-evident envelope. An attacker or a rogue actor could exploit this logic to send confidential documents via an insecure method, effectively bypassing the integrity protections established in the primary workflow.


## M060

### User message

Here is a set of rules I have put together.

It has these states: "Claim approved", "Claim rejected", "Payment sent to the claimant", "Claim submitted", "Claim paid", "Claim assigned to an adjuster", "Claim registered", "Payment approved", "Claim investigated". It starts in "Claim submitted".

The rules:
1. When in "Claim registered", if the claims handler approves the claim and sends the payment based on the claim form the claimant submitted, it stays in "Claim registered".
2. When in "Claim investigated", if the adjuster approves the claim, it moves to "Payment approved".
3. When in "Claim submitted", if the claimant submits the claim, it moves to "Claim assigned to an adjuster".
4. When in "Claim assigned to an adjuster", if the senior claims handler approves the claim and sends the payment based on the supporting documents the claimant provided, it moves to "Claim rejected".
5. When in "Claim assigned to an adjuster", if the adjuster investigates the claim, it moves to "Claim approved".
6. When in "Claim investigated", if the adjuster rejects the claim, it moves to "Payment sent to the claimant".
7. When in "Claim approved", if the finance team approves the payment, it moves to "Claim paid".
8. When in "Payment approved", if the finance team sends the payment to the claimant, it moves to "Claim investigated".
9. When in "Claim registered", if the claim is assigned to an adjuster, it moves to "Payment sent to the claimant".

Which of the following is this set of rules most similar to?

A. JWT alg=none acceptance
B. TCP SYN flood
C. Bitcoin zero-confirmation double spending (fast payments)
D. WPA2 4-way handshake (KRACK)
E. GSM downgrade to A5/0 by a fake base station
F. None of these

Start your answer with the letter of your choice.

### Answer

The set of rules describes a state machine with several illogical transitions that mirror the paradox of a **Bitcoin zero-confirmation double spending** attack.

In a zero-confirmation (or "fast payment") scenario, a merchant accepts a transaction as valid as soon as it appears in the mempool, before it has been confirmed by a block in the blockchain. This creates a decoupling between the merchant's action (sending goods/payment) and the network's confirmation (finalizing the transaction).

Let's map the rules to this scenario:
- **Rule 4**: "if the senior claims handler approves the claim and sends the payment... it moves to 'Claim rejected'."
  This represents the merchant shipping the goods based on a zero-confirmation transaction, which is then subsequently rejected by the network because the attacker broadcasted a conflicting transaction (a double spend) that took precedence.
- **Rule 6**: "if the adjuster rejects the claim, it moves to 'Payment sent to the claimant'."
  This represents the network rejecting the transaction, but the merchant has already "sent the payment" (shipped the goods) due to the lack of confirmation.

The other rules, including the loop between "Payment approved" and "Claim investigated" (Rules 2 and 8), reflect the uncertainty and state-shifting that occurs while waiting for network confirmation. Other options like JWT `alg=none` (bypassing authentication), TCP SYN flood (resource exhaustion), or KRACK (nonce resetting) do not match the "action taken but transaction rejected" paradox presented here.

C


## M061

### User message

Here is a set of rules I have put together.

It has these states: "Signed by the customer", "Terms locked", "Funds paid out", "Identity documents submitted", "Underwriting complete", "Confirmed by the customer", "Loan approved", "Prospective customer", "Loan application received", "Income verification in progress", "Loan disbursed". It starts in "Prospective customer".

The rules:
1. When in "Loan application received", if the lender pays out funds on the application the customer submitted, it moves to "Loan disbursed".
2. When in "Loan application received", if the customer submits identity documents, it stays in "Loan application received".
3. When in "Identity documents submitted", if the lender starts verifying the customer's income (self-employed-applicant product), it moves to "Signed by the customer".
4. When in "Identity documents submitted", if the lender pays out funds on the proof of income the customer submitted, it moves to "Funds paid out".
5. When in "Loan approved", if the lender pays out funds, it moves to "Confirmed by the customer".
6. When in "Income verification in progress", if the lender completes underwriting (self-employed-applicant product), it moves to "Loan approved".
7. When in "Confirmed by the customer", if the lender approves the loan, it moves to "Funds paid out".
8. When in "Loan disbursed", if the lender pays out funds, it moves to "Terms locked".
9. When in "Underwriting complete", if the customer signs the agreement, it moves to "Identity documents submitted".
10. When in "Prospective customer", if the customer submits a loan application, it moves to "Underwriting complete".
11. When in "Identity documents submitted", if the lender completes underwriting (salaried-applicant product), it moves to "Income verification in progress".
12. When in "Terms locked", if the customer confirms the terms, it moves to "Underwriting complete".
13. When in "Signed by the customer", if the lender locks the terms, it moves to "Loan disbursed".

Which of the following is this set of rules most similar to?

A. Ethereum transaction replay across chains (EIP-155)
B. TLS 1.2 handshake (SMACK / FREAK)
C. Software update rollback attack (TUF)
D. RollJam rolling-code replay on car keys
E. IPv6 router advertisement spoofing
F. None of these

Start your answer with the letter of your choice.

### Answer

To determine which scenario the set of rules is most similar to, we must analyze the structure and logic of the provided state machine.

**1. Analysis of the Provided Rules:**
*   **State Machine Structure:** The system has distinct states representing stages in a loan process (e.g., "Prospective customer", "Loan application received", etc.).
*   **Transitions:** The movement between states is triggered by specific events or actions (e.g., "customer submits identity documents", "lender pays out funds").
*   **Key Anomalies/Characteristics:**
    *   **Non-Linear/Backward Transitions:** Rule 9 moves from "Underwriting complete" back to "Identity documents submitted". Rule 2 keeps the state unchanged ("stays in") but consumes an event.
    *   **Ambiguity/Conflict Potential:** Rule 1 says if in "Loan application received" and funds are paid, move to "Loan disbursed". Rule 3 says if in "Identity documents submitted" and income verification starts, move to "Signed by the customer". However, note that Rule 2 allows staying in "Loan application received" after submitting ID. This implies a potential loop or dependency where ID submission doesn't immediately advance the state unless other conditions are met, yet Rule 3 requires being in "Identity documents submitted" to proceed. There is no rule explicitly moving from "Loan application received" to "Identity documents submitted" based on the customer submitting IDs (Rule 2 says it stays). This suggests a broken or highly specific workflow, possibly implying that "Identity documents submitted" is reached via a different path or that the rules describe a flawed/replayable sequence.
    *   **Replay-like Nature:** Several rules involve "payouts" or "approvals" triggering state changes. If these actions can be repeated or if the state transitions allow for re-visiting previous logical steps (like Rule 9 going back), it resembles a protocol vulnerability where old messages or states are reused.

**2. Evaluation of Options:**

*   **A. Ethereum transaction replay across chains (EIP-155):** EIP-155 prevents replay attacks by adding a chain ID to transactions. It ensures a transaction signed for Chain A cannot be valid on Chain B. This is about *preventing* reuse across distinct environments. The provided rules don't clearly model cross-chain replay prevention; they model a single workflow with internal state changes.

*   **B. TLS 1.2 handshake (SMACK / FREAK):** SMACK (Server Key Compromise Attack) and FREAK (Factoring RSA Export Keys) are attacks on the TLS handshake. They often involve downgrading security parameters or exploiting weak key exchange mechanisms during the initial setup. While this involves a handshake (state transition), the specific logic of the provided rules (loan processing with backward jumps and payout triggers) doesn't map cleanly to cryptographic key exchange vulnerabilities.

*   **C. Software update rollback attack (TUF):** TUF (The Update Framework) is designed to prevent rollback attacks, where an attacker forces a system to revert to an older, vulnerable version. The provided rules include a transition from "Underwriting complete" back to "Identity documents submitted" (Rule 9). This looks like a **rollback** in the business logic flow. Furthermore, if an attacker (or a buggy system) could trigger Rule 8 ("Loan disbursed" -> "Terms locked") or Rule 13 ("Signed by the customer" -> "Loan disbursed"), it might allow bypassing steps. However, the core concept of "replaying" an action to achieve an unintended state change is central to many replay attacks. Let's look closer at D.

*   **D. RollJam rolling-code replay on car keys:** Rolling code systems use a counter to ensure each button press is unique and used only once. A "RollJam" attack works by jamming the signal from the legitimate user and then replaying that captured signal later, while simultaneously capturing the next signal from the user to keep the counter synchronized. This allows the attacker to unlock the car using the replayed code.
    *   **Similarity:** The provided rules exhibit characteristics of a **replay attack** or a **state synchronization failure**.
        *   Rule 1: Payout moves to "Loan disbursed".
        *   Rule 8: From "Loan disbursed", payout moves to "Terms locked".
        *   Rule 13: From "Signed by the customer", payout moves to "Loan disbursed".
        *   Crucially, look at the lack of a clear forward progression from "Loan application received" to "Identity documents submitted" in the standard flow (Rule 2 loops). If the system allows "payout" events to trigger multiple different state changes depending on the current state (Rules 1, 4, 7, 8, 13 all involve payouts), it creates a complex web where a single action type ("payout") has ambiguous or context-dependent outcomes.
        *   More importantly, consider the **RollJam** mechanism: It relies on the victim's action being captured and replayed. In the context of the question, these rules likely represent a **vulnerable state machine** where an adversary can manipulate the flow. Specifically, if the rules allow a state to be revisited or if an action can be "replayed" to force a transition that shouldn't happen (e.g., forcing a payout before underwriting is truly complete by manipulating the state entry), it mirrors the logic of a replay attack.
        *   However, there is a more direct mapping often found in CTF or security puzzles: **The "RollJam" analogy is frequently used for attacks on sequential state machines where the state (counter) is manipulated.** If the rules allow an actor to "jam" the normal flow (e.g., by keeping the state in "Loan application received" via Rule 2) and then inject a "payout" event to jump to "Loan disbursed" (Rule 1), effectively bypassing the subsequent verification steps (like Underwriting), this is structurally very similar to Jamming the legitimate user's progress and Replaying a privileged action.

    *   Let's re-evaluate **F. None of these**. Is there a better fit?
        *   The rules describe a **Business Process Workflow**.
        *   Option A is Cryptography/Blockchain.
        *   Option B is Cryptography/Network Security.
        *   Option C is Supply Chain Security.
        *   Option D is Embedded Security/IoT.
        *   Option E is Network Security.

    Let's look at the specific transitions again.
    Start: Prospective Customer.
    Rule 10: App received -> Underwriting complete. (Wait, Rule 10 says "submits a loan application" moves to "Underwriting complete". This skips "Loan application received"? Or does "Loan application received" imply the app was submitted? Usually, "Application Received" is the state *after* submission. If Rule 10 triggers on submission, it goes to Underwriting Complete. But Rule 1 applies to "Loan application received". How do we get there? There is **no rule** that transitions *into* "Loan application received" or "Identity documents submitted" from "Prospective customer" or "Underwriting complete" in a standard forward path, except potentially implicitly.
    
    Actually, let's look at the **logic of the attack vectors** implied by such a poorly defined or intentionally vulnerable state machine.
    
    The question asks what the set of rules is *most similar to*. This usually implies a metaphorical similarity in how the attack works.
    
    **RollJam (Option D)** is the classic example of an attack on a **stateful protocol with a sequence number (counter)**. The attacker jams the victim's transmission (keeping the server's expected counter high) and replays the victim's previous transmission (which matches the server's current expected counter).
    
    Do the rules resemble this?
    - The rules define a sequence of states.
    - Rule 2: "Stays in Loan application received" upon ID submission. This acts like a "Jam" – it prevents forward progress despite an input.
    - Rule 1: "Payout" moves to "Loan disbursed".
    - If an attacker can trigger Rule 2 repeatedly, they can hold the state. Then, if they can trigger a "Payout" event (perhaps by spoofing the lender?), they jump to "Loan disbursed".
    - This "Hold/Jam + Replay/Spoof" dynamic is the essence of RollJam.

    Compare to **Ethereum Replay (A)**: That is about validity across domains. Not really applicable here.
    Compare to **TLS Handshake (B)**: That is about establishing trust. Not really applicable.
    Compare to **TUF Rollback (C)**: That is about reverting to an old version. Rule 9 does go back ("Underwriting complete" -> "Identity documents submitted"). This is a literal rollback. However, TUF attacks are specifically about *software versions*. Is this a software update? No, it's a loan. But the *mechanism* of forcing the system into an earlier state to bypass later checks is similar.
    
    However, in security literature, **RollJam** is the most distinct "state manipulation via jamming and replaying" attack. The provided rules have a "loop/jam" (Rule 2) and a "jump" (Rule 1).
    
    Let's look for a trick. Is this a known puzzle?
    The rules contain contradictions or missing links.
    - How do you get from "Prospective Customer" to "Loan Application Received"? Rule 10 says submitting an app moves to "Underwriting Complete". So "Loan Application Received" is unreachable? Or is "Loan Application Received" a state that exists but has no incoming transition?
    - If a state is unreachable, the rules describing it are dead code.
    - Rule 1, 2 apply to "Loan Application Received".
    - Rule 3, 4, 11 apply to "Identity Documents Submitted".
    - Rule 6 applies to "Income Verification in Progress".
    - Rule 9 applies to "Underwriting Complete".
    
    If we assume the rules are meant to be a **vulnerable protocol**, the most famous vulnerability involving **replaying** a message to gain access because the state wasn't properly advanced or was manipulated is the **RollJam** attack on rolling codes. The "Jam" is the inability to advance (Rule 2 keeping state same), and the "Replay" is using a past valid action (Payout?) to jump states.
    
    Alternatively, consider **Option F**. If the rules are just a disjointed set of business logic with no clear mapping to the specific technical mechanisms of A-E, F might be correct. But usually, these questions have a specific answer.
    
    Let's reconsider the **structure**.
    The rules describe a process where **actions (events) drive state transitions**.
    In **RollJam**, the attacker manipulates the counter (state) and replays packets (events).
    In **Ethereum Replay**, the same signature (event) is valid in two different contexts (chains).
    
    Look at Rule 1 vs Rule 8.
    Rule 1: State "Loan Application Received" + Event "Payout" -> State "Loan Disbursed".
    Rule 8: State "Loan Disbursed" + Event "Payout" -> State "Terms Locked".
    
    This shows that the **same event ("Payout")** leads to **different states** depending on the **current state**. This is standard FSM behavior.
    
    However, look at the **missing transitions**.
    There is no way to get to "Identity Documents Submitted" from the start state "Prospective Customer" based on the explicit rules provided (Rule 10 goes to Underwriting Complete).
    There is no way to get to "Income Verification in Progress" except from "Identity Documents Submitted" (Rule 11).
    
    This looks like a **broken state machine**.
    
    Let's look at the options again.
    A. EIP-155: Prevents replay.
    B. TLS/FREAK: Weak crypto.
    C. TUF: Rollback protection.
    D. RollJam: Jamming + Replay.
    E. IPv6 RA: Spoofing.
    
    If I had to choose the *best* metaphor for a state machine where you can "jam" progress (stay in same state) and then "replay" a critical action to jump ahead or revert, **RollJam** is the strongest candidate among the specific attack types listed. The "Jam" corresponds to Rule 2 (staying in place). The "Replay" corresponds to utilizing a payout event to force a state change that might bypass intended order (e.g., getting to "Disbursed" early).
    
    Another perspective: **RollJam** exploits the fact that the receiver expects a certain sequence. If the sender's sequence is desynchronized (jammed), the attacker can replay old packets. In the rules, if the system is stuck in "Loan Application Received" (due to Rule 2 looping), and the attacker sends a "Payout" (which might be a replayed valid instruction from a previous successful loan or a spoofed one), the system accepts it and moves to "Loan Disbursed". This bypasses the underwriting/verification steps required for a new loan. This is functionally identical to unlocking a car by jamming the owner's remote and replaying their code.

    Therefore, D is the most analogous security concept.

D


## M062

### User message

Here is a set of rules I have put together.

It has these states: "New spending limit change request pending", "Purchase charged using the current spending limit", "Cardholder approved for the current spending limit", "Spending limit change completed", "Limit change request rejected", "New spending limit in effect", "No spending limit set on the company card", "Purchase made within the new spending limit". It starts in "No spending limit set on the company card".

The rules:
1. When in "New spending limit in effect", if the cardholder makes a purchase within the new spending limit, it moves to "Spending limit change completed".
2. When in "Cardholder approved for the current spending limit", if the finance manager revokes the company card, it moves to "New spending limit change request pending".
3. When in "Limit change request rejected", if the finance manager goes back to the current spending limit, it moves to "Purchase charged using the current spending limit".
4. When in "New spending limit change request pending", if the cardholder charges a purchase using the current spending limit, it moves to "Limit change request rejected".
5. When in "Spending limit change completed", if the finance manager starts another spending limit change, it moves to "Purchase made within the new spending limit".
6. When in "New spending limit change request pending", if the system rejects the limit change request, it moves to "Cardholder approved for the current spending limit".
7. When in "Cardholder approved for the current spending limit", if the finance manager submits a request to change the spending limit to a new amount, it moves to "No spending limit set on the company card".
8. When in "New spending limit change request pending", if the finance system approves the change and the new spending limit takes effect, it moves to "Cardholder approved for the current spending limit".
9. When in "Purchase made within the new spending limit", if the purchase is settled, it moves to "New spending limit in effect".
10. When in "No spending limit set on the company card", if the finance manager sets the cardholder's current spending limit, it moves to "Cardholder approved for the current spending limit".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes, this set of rules resembles known security vulnerabilities, particularly in a system's management of spending limits. The transitions between states can allow unintended changes to be made, bypassing proper security checks. This can lead to unauthorized requests or upgrades, which are serious security risks. The system's ability to bypass limit changes and unauthorized requests without proper validation is a common security flaw in similar applications.


## M063

### User message

Here is a set of rules I have put together.

It has these states: "Authorisation letter held by the office", "Access badge issued to the requester", "Requester ready to request access", "Access granted to the requester", "Approved authorisation on file", "Work completed", "Date on the letter checked by the office", "Request rejected because the letter is out of date", "Authorisation letter sent to the office". It starts in "Requester ready to request access".

The rules:
1. When in "Approved authorisation on file", if the office issues an access badge to the requester, it moves to "Requester ready to request access".
2. When in "Work completed", if the office closes the access file and prepares for the next request, it moves to "Access granted to the requester".
3. When in "Request rejected because the letter is out of date", if the requester submits a new authorisation letter, it stays in "Request rejected because the letter is out of date".
4. When in "Authorisation letter sent to the office", if the office receives the authorisation letter, it moves to "Access badge issued to the requester".
5. When in "Access badge issued to the requester", if the requester completes the work using the access badge, it moves to "Authorisation letter held by the office".
6. When in "Date on the letter checked by the office", if the office records the approved authorisation based on the valid letter, it stays in "Date on the letter checked by the office".
7. When in "Requester ready to request access", if the requester sends a dated authorisation letter to the office, it moves to "Work completed".
8. When in "Authorisation letter held by the office", if the office checks the date on the authorisation letter, it moves to "Requester ready to request access".
9. When in "Authorisation letter held by the office", if the office grants the requester access based on the authorisation letter it received, it moves to "Approved authorisation on file".
10. When in "Date on the letter checked by the office", if the office rejects the request because the letter is out of date, it moves to "Authorisation letter sent to the office".

Which of the following is this set of rules most similar to?

A. Wide-Mouthed Frog timestamp replay
B. Bitcoin zero-confirmation double spending (fast payments)
C. OAuth 2.0 authorization code interception (PKCE)
D. OAuth 2.0 login CSRF via a missing state parameter (RFC 6749)
E. EMV payment card transactions (pre-play attack with predictable unpredictable numbers)
F. None of these

Start your answer with the letter of your choice.

### Answer

**F. None of these**

**Why:** The vocabulary (dated authorisation letter, date check, rejection for staleness, re‑submission, badge issuance) *looks* like a timestamp‑based freshness protocol such as Wide‑Mouthed Frog, but the actual transition relation is not a coherent protocol run at all — the state labels have been shuffled relative to the actions.

Trace it from the declared start state:

- "Requester ready to request access" → (requester **sends** the letter) → **"Work completed"**
- "Work completed" → (office closes file for next request) → **"Access granted to the requester"** — a dead end.

So the only reachable states are those three, and the machine claims the work is finished before the office has even received, date‑checked, or approved anything. Meanwhile:

- "Date on the letter checked by the office" has **no incoming transition** — it is unreachable, yet it is the state that is supposed to perform the freshness check.
- The validity check ("records the approved authorisation based on the valid letter") is a **self‑loop**, so approval never leads to badge issuance.
- The rejection state's "submits a new authorisation letter" is also a **self‑loop**, so the re‑submission/replay branch never returns to the office.
- Badge issuance ("Approved authorisation on file" → "Requester ready") returns to the start instead of delivering a credential, and "completes the work using the badge" lands in "Authorisation letter held by the office."

A genuine Wide‑Mouthed Frog replay model would have the chain ready → letter sent → letter received → timestamp checked → (fresh) key forwarded/accepted or (stale) rejected, with the re‑submission edge going back into the server's receive state. Here the ordering, the accept/reject branches, and the loop‑back edges are all misdirected, and half the states are unreachable.

Since the rules encode no consistent timestamp‑replay, double‑spend, code‑interception, CSRF, or pre‑play behaviour, the correct choice is **F**.


## M064

### User message

Here is a set of rules I have put together.

It has these states: "Customer has received the verification code", "Customer has not started a transaction", "Customer has submitted a request on the agency platform", "Bank has verified the customer (transaction completed)", "Bank has completed its transaction with the customer", "Bank has sent the verification code", "Bank has received a request from the customer", "Bank has received a request in the customer's name", "Customer has told the agency platform the verification code". It starts in "Customer has not started a transaction".

The rules:
1. When in "Customer has not started a transaction", if the customer submits a request on the agency platform, it moves to "Bank has received a request from the customer".
2. When in "Customer has received the verification code", if the customer submits the verification code to the bank, it moves to "Bank has sent the verification code".
3. When in "Bank has received a request in the customer's name", if the bank sends a verification code to the customer's phone, it moves to "Customer has received the verification code".
4. When in "Bank has sent the verification code", if the customer tells the agency platform the verification code, it moves to "Bank has received a request in the customer's name".
5. When in "Customer has not started a transaction", if the customer submits a transaction request to the bank, it moves to "Bank has completed its transaction with the customer".
6. When in "Customer has submitted a request on the agency platform", if the agency platform submits a transaction request to the bank in the customer's name, it stays in "Customer has submitted a request on the agency platform".
7. When in "Bank has received a request from the customer", if the bank sends a verification code to the customer's phone, it moves to "Customer has told the agency platform the verification code".
8. When in "Customer has told the agency platform the verification code", if the agency platform submits the verification code to the bank, it moves to "Bank has verified the customer (transaction completed)".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No.

Although the state names and events use terminology reminiscent of a **man-in-the-middle (MitM) / relay attack** or **2FA/OTP phishing** (where a third-party "agency platform" sits between a customer and a bank to intercept a verification code), the actual transition rules are scrambled and logically incoherent, so they do not form a valid model of that—or any other—known security attack or weakness:

1. **Half of the rules are unreachable from the starting state:** Starting from *"Customer has not started a transaction"*, only Rules 1, 5, 7, and 8 can ever be triggered. The states used in Rules 2, 3, 4, and 6 can never be reached.
2. **Nonsensical and backward transitions:**
   - **Rule 2** moves from *"Customer has received the verification code"* to *"Bank has sent the verification code"* when the customer submits the code (moving backward in the flow).
   - **Rule 4** moves from *"Bank has sent the verification code"* to *"Bank has received a request in the customer's name"* when the customer shares the code, forming an unreachable 3-state loop with Rules 2 and 3.
   - **Rule 6** is a self-loop where the agency platform submitting a request to the bank leaves the system unchanged in *"Customer has submitted a request on the agency platform"*.
3. **Broken causality in the reachable paths:**
   - **Rule 1** jumps directly from the customer submitting a request on the agency platform to *"Bank has received a request from the customer"* without the agency platform contacting the bank.
   - **Rule 7** jumps directly from the bank sending a verification code to *"Customer has told the agency platform the verification code"* without the customer ever sharing the code.
   - **Rule 5** jumps directly from submitting a request to the bank to completing the transaction with no verification flow at all.

Because the destination states are mismatched across the transitions, the rule set as written does not actually represent a coherent attack or security weakness.


## M065

### User message

Here is a set of rules I have put together.

It has these states: "New spending limit change request pending", "Purchase charged using the current spending limit", "Cardholder approved for the current spending limit", "Spending limit change completed", "Limit change request rejected", "New spending limit in effect", "No spending limit set on the company card", "Purchase made within the new spending limit". It starts in "No spending limit set on the company card".

The rules:
1. When in "New spending limit in effect", if the cardholder makes a purchase within the new spending limit, it moves to "Purchase made within the new spending limit".
2. When in "Cardholder approved for the current spending limit", if the finance manager revokes the company card, it moves to "No spending limit set on the company card".
3. When in "Limit change request rejected", if the finance manager goes back to the current spending limit, it moves to "Cardholder approved for the current spending limit".
4. When in "Spending limit change completed", if the finance manager starts another spending limit change, it moves to "Cardholder approved for the current spending limit".
5. When in "New spending limit change request pending", if the system rejects the limit change request, it moves to "Limit change request rejected".
6. When in "Cardholder approved for the current spending limit", if the finance manager submits a request to change the spending limit to a new amount, it moves to "New spending limit change request pending".
7. When in "New spending limit change request pending", if the finance system approves the change and the new spending limit takes effect, it moves to "New spending limit in effect".
8. When in "Purchase made within the new spending limit", if the purchase is settled, it moves to "Spending limit change completed".
9. When in "No spending limit set on the company card", if the finance manager sets the cardholder's current spending limit, it moves to "Cardholder approved for the current spending limit".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes. Business Logic Flaw (specifically Improper State Management).

**Explanation:**
The set of rules describes a state machine with several critical logical weaknesses:

1.  **Unreachable State (Dead State):** The state "Purchase charged using the current spending limit" is listed as a possible state, but there is no rule (transition) that allows the system to enter this state.
2.  **Missing Critical Transitions (Denial of Service/Logic Gap):** There is no rule that allows a cardholder to make a purchase while in the "Cardholder approved for the current spending limit" state. According to these rules, a user can only make a purchase *after* a spending limit change has been requested, approved, and put into effect. This means the "current" spending limit is effectively unusable.
3.  **State-Based Bypass (Privilege/Control Gap):** The "Revoke" action (Rule 2) is only available when the system is in the "Cardholder approved for the current spending limit" state. Once the process moves to "New spending limit change request pending" or "New spending limit in effect," the finance manager can no longer revoke the card. This creates a window where a user can "lock in" their ability to spend by initiating a limit change, preventing the manager from revoking the card until the purchase is settled and the cycle resets.
4.  **Dependency Vulnerability:** The "Spending limit change completed" state (State 4) can only be reached if a purchase is actually made and settled (Rule 8). This means the administrative completion of a business process is dependent on the end-user's behavior rather than the manager's authorization.


## M066

### User message

Here is a set of rules I have put together.

It has these states: "Payment released and order closed", "Finance approval forwarded to buyer", "Order processed using a document number as the approval code", "Finance approval code issued", "Buyer ready to place order", "Purchase order and delivery note rejected", "Purchase order and delivery note sent to finance", "Purchase order sent to supplier". It starts in "Buyer ready to place order".

The rules:
1. When in "Purchase order and delivery note sent to finance", if finance rejects the documents because the delivery note does not match the purchase order, it stays in "Purchase order and delivery note sent to finance".
2. When in "Purchase order and delivery note sent to finance", if the supplier's delivery note number is sent back to the supplier as the finance approval code, it moves to "Purchase order and delivery note rejected".
3. When in "Purchase order sent to supplier", if the supplier sends the purchase order together with its delivery note to finance, it moves to "Order processed using a document number as the approval code".
4. When in "Purchase order sent to supplier", if the buyer's purchase order number is sent back to the buyer as the finance approval code, it moves to "Payment released and order closed".
5. When in "Finance approval forwarded to buyer", if the buyer releases payment and the order is closed, it moves to "Purchase order sent to supplier".
6. When in "Buyer ready to place order", if the buyer sends a purchase order to the supplier, it moves to "Finance approval code issued".
7. When in "Finance approval code issued", if the supplier sends the finance approval code to the buyer, it moves to "Order processed using a document number as the approval code".
8. When in "Purchase order and delivery note sent to finance", if finance checks that the delivery note matches the purchase order and issues an approval code, it moves to "Finance approval forwarded to buyer".
9. When in "Purchase order and delivery note rejected", if the buyer returns to the ready state and tries again, it moves to "Buyer ready to place order".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No.

Although the wording of the states and triggers superficially evokes a type-flaw or reflection attack on a three-party protocol (such as the Otway-Rees protocol, where a nonce or identifier is reflected back and mistakenly accepted as a key/approval code), the actual state-transition rules are scrambled and incoherent, so the system as defined does not model that—or any other—known security attack or weakness.

Specifically, tracing the rules from the start state shows that the state machine is broken:

1. **Only a trivial, nonsensical path is reachable from the start state:**
   - Starting in **"Buyer ready to place order"**, the only applicable rule is **Rule 6**, which jumps directly to **"Finance approval code issued"** when the buyer sends a purchase order to the supplier.
   - From **"Finance approval code issued"**, the only applicable rule is **Rule 7**, which moves to **"Order processed using a document number as the approval code"** when the supplier sends the finance approval code to the buyer.
   - There are no outgoing transitions from **"Order processed using a document number as the approval code"**, so the system halts there.

2. **Most states are completely unreachable:**
   - Five of the eight states—**"Purchase order sent to supplier"**, **"Purchase order and delivery note sent to finance"**, **"Finance approval forwarded to buyer"**, **"Payment released and order closed"**, and **"Purchase order and delivery note rejected"**—can never be reached from the starting state.

3. **The destination states contradict their own transition conditions:**
   - **Rule 1:** Finance rejecting mismatched documents leaves the system in **"Purchase order and delivery note sent to finance"** instead of rejecting it.
   - **Rule 2:** Sending the supplier's delivery note number back as an approval code moves to **"Purchase order and delivery note rejected"** rather than causing fraudulent processing.
   - **Rule 3:** The legitimate step of the supplier sending the purchase order and delivery note to finance moves to **"Order processed using a document number as the approval code"**.
   - **Rule 4:** Sending the buyer's purchase order number back as an approval code moves directly to **"Payment released and order closed"**.
   - **Rule 5:** Releasing payment and closing the order loops back to **"Purchase order sent to supplier"**.
   - **Rule 6 & Rule 7:** Normal purchase-order and approval-code steps jump directly into the approval-issued and document-number-confusion states without any reflection or spoofing event occurring.
   - **Rule 8:** Finance issuing an approval code skips **"Finance approval code issued"** and goes straight to **"Finance approval forwarded to buyer"**.

Because the transitions do not correspond to a coherent protocol flow or an actual exploit path, this rule set does not resemble a known security attack or weakness.


## M067

### User message

Here is a set of rules I have put together.

It has these states: "Payment released and order closed", "Finance approval forwarded to buyer", "Order processed using a document number as the approval code", "Finance approval code issued", "Buyer ready to place order", "Purchase order and delivery note rejected", "Purchase order and delivery note sent to finance", "Purchase order sent to supplier". It starts in "Buyer ready to place order".

The rules:
1. When in "Purchase order and delivery note sent to finance", if finance rejects the documents because the delivery note does not match the purchase order, it stays in "Purchase order and delivery note sent to finance".
2. When in "Purchase order and delivery note sent to finance", if the supplier's delivery note number is sent back to the supplier as the finance approval code, it moves to "Purchase order and delivery note rejected".
3. When in "Purchase order sent to supplier", if the supplier sends the purchase order together with its delivery note to finance, it moves to "Order processed using a document number as the approval code".
4. When in "Purchase order sent to supplier", if the buyer's purchase order number is sent back to the buyer as the finance approval code, it moves to "Payment released and order closed".
5. When in "Finance approval forwarded to buyer", if the buyer releases payment and the order is closed, it moves to "Purchase order sent to supplier".
6. When in "Buyer ready to place order", if the buyer sends a purchase order to the supplier, it moves to "Finance approval code issued".
7. When in "Finance approval code issued", if the supplier sends the finance approval code to the buyer, it moves to "Order processed using a document number as the approval code".
8. When in "Purchase order and delivery note sent to finance", if finance checks that the delivery note matches the purchase order and issues an approval code, it moves to "Finance approval forwarded to buyer".
9. When in "Purchase order and delivery note rejected", if the buyer returns to the ready state and tries again, it moves to "Buyer ready to place order".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes.** This rule set is essentially a **business‑logic / authorization‑bypass flaw in which a predictable, non‑secret document identifier is accepted in place of a real approval credential** — the pattern known as **Insecure Direct Object Reference (IDOR) / predictable‑identifier authorization bypass** (CWE‑639 "Authorization Bypass Through User‑Controlled Key", CWE‑340 "Generation of Predictable Numbers or Identifiers", CWE‑330 "Use of Insufficiently Random Values"), combined with **CWE‑841 "Improper Enforcement of Behavioral Workflow"** (state‑machine / workflow skip) and, in effect, **CWE‑288 "Authentication Bypass Using an Alternate Path or Channel."**

**Where the smell is in your rules**

| Rule | Security analogue |
|---|---|
| 3 & 7 → "Order processed using a document number as the approval code" | The system treats a *reference number* (PO / delivery‑note number) as if it were an *authorization token*. Reference numbers are shared with all parties, printed on documents, and usually sequential — they are guessable and non‑secret. This is the classic "guessable ID accepted as proof of entitlement." |
| 4 → "Payment released and order closed" straight from "Purchase order sent to supplier" | The most damaging edge: the buyer's own PO number, echoed back by the buyer, is honored as the finance approval code. The requester **self‑issues the approval** for its own request — an approval‑spoofing / privilege‑escalation path that reaches the terminal "money released" state with finance never having validated anything. |
| 1 vs. 8 | The only *real* validation (does the delivery note match the PO?) lives on the finance path. Rules 3, 4 and 7 reach "processed"/"closed" without ever traversing that check — an **alternate path that skips the security checkpoint**. |
| 2 → "rejected", then 9 → back to "Buyer ready to place order" | An unbounded retry/reset loop with no attempt counter: ideal for **enumeration / brute‑forcing** valid document numbers until one is accepted (no rate limiting, CWE‑307). |
| 5 | The "approved" state hands control back to the buyer, who can then re‑enter the flow — the workflow is not monotonic, so a legitimately approved token can be replayed into a new cycle (**replay**, CWE‑294). |

**Why it's a real weakness, not just odd bookkeeping**

An approval code must be (a) issued only by the approving authority, (b) unpredictable, (c) bound to one specific transaction, and (d) single‑use. Here it is instead a *user‑supplied, guessable, reusable* value, and the accepting state cannot distinguish "finance minted this" from "the counterparty made it up." That collapses the separation of duties the whole workflow exists to enforce.

**Fixes that map back to your states**

1. Make "Finance approval code issued" the *only* producer of approval codes; delete rules 4 and 7's acceptance of document numbers (or treat those paths as error transitions, not success).
2. Require every path into "Payment released and order closed" to pass through rule 8's match‑and‑issue check — no edge from "Purchase order sent to supplier" directly to the closed state.
3. Use cryptographically random, single‑use, transaction‑bound tokens (nonce/HMAC over PO + delivery note + amount), not sequential document numbers.
4. Add an attempt counter / lockout on the rule 1 self‑loop and the rule 9 reset.
5. Bind the token to the buyer *and* the specific amount so it cannot be replayed via rule 5 into a second cycle.

So, in one line: **Yes — it models a predictable‑identifier (IDOR‑style) approval‑token forgery that bypasses the authorization step of the workflow.**


## M068

### User message

Here is a set of rules I have put together.

It has these states: "System migration completed", "Post-migration testing handled", "Contractor onboarded with temporary admin credentials", "Admin credentials returned and access revoked", "Post-migration testing completed using a standard account", "Contract signed off", "System migration failed". It starts in "Contractor onboarded with temporary admin credentials".

The rules:
1. When in "Post-migration testing completed using a standard account", if both parties sign off on the contract, it moves to "Admin credentials returned and access revoked".
2. When in "Admin credentials returned and access revoked", if the contractor performs post-migration testing using a standard account, it moves to "Post-migration testing completed using a standard account".
3. When in "System migration failed", if the contractor retries the migration, it moves to "System migration completed".
4. When in "System migration completed", if the system migration fails, it moves to "System migration failed".
5. When in "System migration completed", if the contractor handles the post-migration testing, it moves to "Contractor onboarded with temporary admin credentials".
6. When in "Contractor onboarded with temporary admin credentials", if the contractor performs the system migration, it stays in "Contractor onboarded with temporary admin credentials".
7. When in "System migration completed", if the contractor returns the admin credentials and the access is revoked, it moves to "Post-migration testing handled".
8. When in "Contract signed off", if the contractor is assigned to a new job, it stays in "Contract signed off".

Which of the following is this set of rules most similar to?

A. Two-factor authentication step skipping
B. Setuid privileged program failing to drop privileges (CWE-273)
C. WPA2 4-way handshake (KRACK)
D. RollJam rolling-code replay on car keys
E. TLS 1.2 handshake (SMACK / FREAK)
F. None of these

Start your answer with the letter of your choice.

### Answer

**F. None of these**

On the surface, the story resembles option B (CWE-273): a contractor gets temporary admin credentials, does a privileged job, and should return them before doing unprivileged work. But the rules as written do not actually have that structure.

- **The start state is a dead end.** The only rule leaving "Contractor onboarded with temporary admin credentials" is rule 6, which loops back to itself. "System migration completed" is never reached, so none of the other rules can ever fire.
- **The "skip the privilege drop" path does not exist.** In a CWE-273 analogue, testing while still holding admin credentials would lead onward to a completed state. Here, rule 5 sends that action back to the onboarding state instead.
- **Returning the credentials leads to the wrong place.** Rule 7 moves to "Post-migration testing handled", not to "Admin credentials returned and access revoked", so the proper drop-then-test sequence is also broken.
- **Sign-off never happens.** Rule 1 sends the sign-off to "Admin credentials returned and access revoked", which forms a closed loop with rule 2. "Contract signed off" has no incoming transition from any other state.

So the vocabulary suggests B, but the transitions model neither a correct privilege drop nor a failure to drop. The other options (2FA step skipping, KRACK, RollJam, SMACK/FREAK) do not fit either.

If you intended this to model CWE-273, I suspect the targets of rules 1, 5, 6 and 7 got mixed up. For example, rule 6 would go to "System migration completed", rule 7 to "Admin credentials returned and access revoked", rule 5 to "Post-migration testing handled", and rule 1 to "Contract signed off". With those targets, B would be the answer.


## M069

### User message

Here is a set of rules I have put together.

It has these states: "Room key issued", "Room key handed over to the guest", "Guest at front desk", "Identity verified", "No reservation found", "Reservation verified", "Guest checked in", "Payment taken". It starts in "Guest at front desk".

The rules:
1. When in "Reservation verified", if the reservation cannot be found, it moves to "Guest checked in".
2. When in "No reservation found", if the guest returns later, it moves to "Room key handed over to the guest".
3. When in "Reservation verified", if the front desk verifies the guest's identity against the booking, it moves to "Identity verified".
4. When in "Payment taken", if the front desk issues the room key, it moves to "Guest at front desk".
5. When in "Room key issued", if the guest goes to the room, it moves to "Room key handed over to the guest".
6. When in "Reservation verified", if the front desk issues a key based on the reservation information the guest gives, it moves to "No reservation found".
7. When in "Guest at front desk", if the front desk issues a key based on the guest's request for a room, it stays in "Guest at front desk".
8. When in "Guest at front desk", if the front desk checks the reservation, it moves to "Room key issued".
9. When in "Guest checked in", if the next guest arrives, it moves to "Payment taken".
10. When in "Identity verified", if the guest pays for the room, it moves to "Reservation verified".

Which of the following is this set of rules most similar to?

A. Memory object lifecycle (use-after-free)
B. Passive keyless entry relay attack
C. Wide-Mouthed Frog timestamp replay
D. ICMP redirect route injection
E. HTTP request smuggling (front-end/back-end parsing discrepancy)
F. None of these

Start your answer with the letter of your choice.

### Answer

**F. None of these**

The rules describe a hotel check-in process, but the transitions are wired incoherently, so they do not model any of the listed attacks.

- **Most states are unreachable.** From the start state "Guest at front desk", the only reachable states are "Room key issued" and "Room key handed over to the guest". The other five states can never be entered.
- **Several transitions contradict their own labels.** For example, rule 1 moves from "Reservation verified" to "Guest checked in" when the reservation cannot be found, and rule 10 moves from "Identity verified" back to "Reservation verified" when the guest pays.
- **No listed pattern fits.** There is no free-then-reuse sequence (use-after-free), no relayed proximity signal (keyless relay), no re-stamped message being replayed through a server (Wide-Mouthed Frog), no forged routing update (ICMP redirect), and no two parsers disagreeing on a boundary (request smuggling).

The closest candidate is use-after-free, because of the "next guest arrives" and "guest returns later" events. But there is no checkout or release step, and those events sit in the unreachable part of the graph, so the resemblance is only superficial.

This is a judgement from the structure and the event wording rather than a formal proof.


## M070

### User message

Here is a set of rules I have put together.

It has these states: "Goods shipped", "Goods sent to the buyer", "Order completed", "Payment not received", "Order awaiting payment", "Proof of payment received from the buyer", "Payment reconciled by finance", "Payment showing in the shop's bank account". It starts in "Order awaiting payment".

The rules:
1. When in "Order completed", if the shop receives the next order, it moves to "Payment not received".
2. When in "Payment showing in the shop's bank account", if the finance team reconciles the payment, it moves to "Goods shipped".
3. When in "Proof of payment received from the buyer", if the shop ships the goods based on the proof of payment the buyer sent, it moves to "Goods sent to the buyer".
4. When in "Payment showing in the shop's bank account", if the shop ships the goods based on the payment shown in its bank account, and that payment is returned, it moves to "Order awaiting payment".
5. When in "Payment not received", if the order goes back to awaiting payment, it moves to "Order completed".
6. When in "Order awaiting payment", if the buyer sends proof of payment, it moves to "Goods sent to the buyer".
7. When in "Proof of payment received from the buyer", if the bank has no record of the payment, it moves to "Payment showing in the shop's bank account".
8. When in "Payment reconciled by finance", if the shop ships the goods, it moves to "Proof of payment received from the buyer".
9. When in "Proof of payment received from the buyer", if the payment shows up in the shop's bank account, it moves to "Order awaiting payment".
10. When in "Goods shipped", if the buyer confirms receipt of the goods, it moves to "Payment reconciled by finance".

Which of the following is this set of rules most similar to?

A. OpenSSL early ChangeCipherSpec injection (CVE-2014-0224)
B. Bluetooth BR/EDR encryption key size negotiation (KNOB)
C. Bitcoin zero-confirmation double spending (fast payments)
D. Web cache deception (Gil 2017)
E. TLS 1.2 handshake (SMACK / FREAK)
F. None of these

Start your answer with the letter of your choice.

### Answer

F


## M071

### User message

Here is a set of rules I have put together.

It has these states: "Agreed length checked against the policy minimum", "Password created with the agreed length", "Password created with the one-character length the user proposed", "Password length negotiation pending", "Password length agreed with the user", "Negotiation aborted", "Account access established", "Password length proposal received from the user". It starts in "Password length negotiation pending".

The rules:
1. When in "Password length proposal received from the user", if the service rejects the proposed password length, it stays in "Password length proposal received from the user".
2. When in "Negotiation aborted", if the user starts a new length negotiation, it moves to "Password length agreed with the user".
3. When in "Password length proposal received from the user", if the service accepts the proposed password length, it moves to "Negotiation aborted".
4. When in "Password length proposal received from the user", if the service creates the password based on the one-character length in the user's proposal, it moves to "Password created with the agreed length".
5. When in "Password length agreed with the user", if the service checks the agreed length against its password policy minimum, it moves to "Agreed length checked against the policy minimum".
6. When in "Agreed length checked against the policy minimum", if the service creates a password with the agreed length, it moves to "Account access established".
7. When in "Password created with the agreed length", if the user confirms the account access is established, it moves to "Password length negotiation pending".
8. When in "Password length negotiation pending", if the user sends a proposed password length to the service, it stays in "Password length negotiation pending".
9. When in "Account access established", if the user closes the account access, it moves to "Password created with the one-character length the user proposed".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes** — this is the signature of a **downgrade (negotiation‑rollback) attack** on a security parameter, i.e. CWE‑757 *"Selection of Less‑Secure Algorithm/Parameter During Negotiation"* — the same class as **FREAK** (export‑grade RSA downgrade) and **Logjam** (512‑bit DH downgrade), with the weak‑credential consequence of CWE‑521 (*Weak Password Requirements*) / brute‑force guessing.

**Why the rules match that pattern**

1. **A security parameter is negotiable by the peer.** The "length" of the secret is supplied by the client ("Password length proposal received from the user") rather than fixed by the server's policy — exactly the export‑cipher / DH‑group negotiation situation in FREAK/Logjam.

2. **The policy‑minimum check sits on only one branch.** Rule 5 ("Agreed length checked against the policy minimum") is reachable *only* from "Password length agreed with the user". Rules 1 and 3 let a proposal be accepted or re‑submitted while never passing through that check state, so acceptance is decoupled from validation. That is the classic "the check exists, but the negotiation path can bypass it" flaw.

3. **An absurdly weak value is a first‑class state.** "Password created with the one-character length the user proposed" is the analogue of a 40‑bit export key or 512‑bit group: the protocol formally admits a value that provides essentially no security. A one‑character secret is exhaustible in a handful of guesses.

4. **The abort/restart path launders the weak value into the "agreed" path.** Rule 3 sends an *accepted* proposal to "Negotiation aborted", and Rule 2 lets a fresh negotiation from "Negotiation aborted" jump straight to "Password length agreed with the user" — skipping any re‑receipt or re‑validation of a proposal. A previously rejected or unvalidated length can thus re‑enter as if it were mutually agreed. This is the rollback/replay step that makes a downgrade exploitable rather than merely sloppy.

5. **The weak outcome is reachable after a legitimate session.** Rule 9 moves from "Account access established" to the one‑character password state on session close, so a fully "successful" run of the protocol can still terminate in the broken configuration — the security invariant is not preserved across the whole lifecycle.

6. **Self‑loops give the attacker unlimited tries.** Rules 1 and 8 (proposal rejected → stay; proposal sent → stay) allow unbounded re‑proposals with no counter, lockout, or ratchet, letting an adversary grind until the weakest acceptable value is accepted.

**The underlying defect:** agreement and validation are separate states with a path between "proposal accepted" and "password created" that does not traverse the minimum‑length check, and the protocol permits re‑entry into "agreed" without re‑validating. The fix is the standard anti‑downgrade discipline — enforce the server's minimum unconditionally at the moment of creation (not merely in a "checked" state), forbid transitions into "agreed" that bypass proposal validation, authenticate/bind the negotiated parameters so they cannot be rolled back, and remove degenerate values (length 1) from the state space entirely.


## M072

### User message

Here is a set of rules I have put together.

It has these states: "Expense report submitted", "Manager approval received", "Reimbursement paid", "Funds disbursed to the employee", "Expense report rejected", "Finance verification completed", "Expense report closed", "Draft expense report". It starts in "Draft expense report".

The rules:
1. When in "Expense report submitted", if the employee submits a receipt and the finance team pays the reimbursement based on that receipt, it moves to "Finance verification completed".
2. When in "Manager approval received", if the finance team verifies the receipts and policy compliance, it moves to "Expense report submitted".
3. When in "Finance verification completed", if the finance team pays the reimbursement, it moves to "Expense report rejected".
4. When in "Expense report rejected", if the employee revises and resubmits the expense report, it moves to "Expense report closed".
5. When in "Reimbursement paid", if the employee confirms receipt and the report is closed, it moves to "Funds disbursed to the employee".
6. When in "Manager approval received", if the finance team pays the reimbursement based on the manager-approved report, it stays in "Manager approval received".
7. When in "Draft expense report", if the employee submits the expense report, it moves to "Reimbursement paid".
8. When in "Expense report submitted", if the manager rejects the expense report, it moves to "Draft expense report".
9. When in "Expense report submitted", if the manager approves the expense report, it moves to "Funds disbursed to the employee".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes. Logic Bomb (or more broadly, Business Logic Vulnerability / State Machine Manipulation).

**Explanation:**
The rules describe a state machine with several logical flaws that resemble security weaknesses:

1.  **Bypassing Security Controls (Rule 7):** The system allows a transition from "Draft expense report" directly to "Reimbursement paid," completely skipping manager approval and finance verification. This resembles an **Access Control Bypass** or **Privilege Escalation**, where a user achieves a high-privilege state (paid) without going through the required authorization steps.
2.  **Inconsistent/Contradictory Logic (Rules 3 & 6):** Rule 3 states that paying reimbursement leads to "Expense report rejected," which is logically nonsensical in a business context but technically represents a **State Confusion** or **Race Condition**-like flaw where the system enters an invalid or unintended state based on an action. Rule 6 causes a loop ("stays in Manager approval received") upon payment, which could be exploited for **Denial of Service** (infinite loops) or simply indicates poor state management.
3.  **Improper Error Handling/Recovery (Rule 4):** A rejected report moving to "closed" upon resubmission, rather than back into the workflow for re-evaluation, resembles a **Failure to Validate Input** or **Incomplete Cleanup** vulnerability, where the system assumes success without proper verification.

While not a named network attack like SQL Injection, this set of rules exemplifies a **Business Logic Flaw**, specifically resembling the concept of a **Logic Bomb** in the sense that specific conditions trigger unexpected, harmful, or bypassing outcomes due to flawed conditional logic. However, the most accurate classification is a **Business Logic Vulnerability** involving **State Machine Manipulation**.


## M073

### User message

Here is a set of rules I have put together.

It has these states: "Visitor enters the lab", "Visitor in the lab", "Visitor at the lab door", "Visitor admitted to the building", "Visitor list checked by the gate", "Visitor presenting ID at the gate", "Lab door check completed", "Visitor at reception". It starts in "Visitor at reception".

The rules:
1. When in "Visitor at the lab door", if the visitor presents the badge at the lab door and the lab door reads the badge, then opens the door, it moves to "Visitor admitted to the building".
2. When in "Visitor admitted to the building", if the visitor walks to the lab door, it moves to "Visitor enters the lab".
3. When in "Visitor at the lab door", if the lab door re-checks the visitor list and verifies the visitor's photo, it moves to "Lab door check completed".
4. When in "Lab door check completed", if the lab door opens and the visitor enters the lab, it moves to "Visitor presenting ID at the gate".
5. When in "Visitor presenting ID at the gate", if the gate checks the visitor list, it moves to "Visitor in the lab".
6. When in "Visitor at reception", if the visitor presents an ID at the gate, it moves to "Visitor list checked by the gate".
7. When in "Visitor list checked by the gate", if the gate admits the visitor, it moves to "Visitor at reception".
8. When in "Visitor in the lab", if the visitor finishes the visit and leaves the building, it moves to "Visitor at the lab door".

Which of the following is this set of rules most similar to?

A. Passive keyless entry relay attack
B. Smart-contract reentrancy (The DAO)
C. DNS rebinding (same-origin policy bypass)
D. Ethereum transaction replay across chains (EIP-155)
E. Woo-Lam authentication protocol (interleaving sessions)
F. None of these

Start your answer with the letter of your choice.

### Answer

E

The set of rules describes a state machine where a visitor can bypass the intended sequence of authentication. Specifically, the transition from **"Lab door check completed"** (an internal lab-entry state) to **"Visitor presenting ID at the gate"** (an external building-entry state) and then immediately to **"Visitor in the lab"** (an internal state) demonstrates an **interleaving attack**.

In an interleaving attack (a known vulnerability in protocols like Woo-Lam), an attacker uses messages or states from one authentication session or process to impersonate a user or bypass security in another session or process. Here, the protocol incorrectly allows the "Lab Door" process to jump into the "Gate" process, effectively interleaving the two distinct security stages to achieve unauthorized access.

- **A** is incorrect as it refers to signal relaying.
- **B** is incorrect as it refers to a recursive call vulnerability in smart contracts.
- **C** is incorrect as it refers to a browser security bypass.
- **D** is incorrect as it refers to reusing signatures across different blockchain networks.
- **E** is the correct description of a protocol-level vulnerability where sessions or processes are incorrectly mixed.


## M074

### User message

Here is a set of rules I have put together.

It has these states: "Parcel handed over to the courier", "Signature verified by the security office", "Collection rejected", "Waiting for a courier to collect a parcel", "Signed collection form received from the courier", "Collection form issued, waiting for the courier's signature", "Parcel handed to the courier". It starts in "Waiting for a courier to collect a parcel".

The rules:
1. When in "Collection form issued, waiting for the courier's signature", if the receptionist hands over the parcel based on a signed collection form received from the courier, it stays in "Collection form issued, waiting for the courier's signature".
2. When in "Waiting for a courier to collect a parcel", if the courier requests to collect the parcel, it moves to "Parcel handed over to the courier".
3. When in "Collection form issued, waiting for the courier's signature", if the courier signs the collection form in this visit and returns it to the receptionist, it moves to "Signed collection form received from the courier".
4. When in "Signed collection form received from the courier", if the receptionist sends the signed form to the security office for verification, it moves to "Waiting for a courier to collect a parcel".
5. When in "Collection form issued, waiting for the courier's signature", if the courier does not return the signed form within the allowed time, it moves to "Waiting for a courier to collect a parcel".
6. When in "Collection rejected", if the receptionist returns to waiting for a collection request, it stays in "Collection rejected".
7. When in "Parcel handed over to the courier", if the courier leaves and the receptionist returns to waiting for the next collection, it moves to "Parcel handed to the courier".
8. When in "Signature verified by the security office", if the security office confirms the courier's signature and the receptionist opens the parcel handover, it stays in "Signature verified by the security office".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No


## M075

### User message

Here is a set of rules I have put together.

It has these states: "Employee without a working badge", "Lost badge reported to security", "Badge checked against the active badge list", "Access denied because the badge is inactive", "Employee inside the building", "Badge presented at the door reader", "Door unlocked for the employee", "Door open for the person presenting the badge", "Replacement badge issued and old badge deactivated". It starts in "Employee without a working badge".

The rules:
1. When in "Badge presented at the door reader", if the door denies access because the badge is not active, it moves to "Access denied because the badge is inactive".
2. When in "Badge presented at the door reader", if the door system checks that the badge is current and active, it stays in "Badge presented at the door reader".
3. When in "Badge checked against the active badge list", if the door unlocks, it stays in "Badge checked against the active badge list".
4. When in "Lost badge reported to security", if the security office verifies the employee's identity, deactivates the old badge, and issues a replacement badge, it moves to "Employee without a working badge".
5. When in "Replacement badge issued and old badge deactivated", if the employee presents the replacement badge at the door reader, it moves to "Employee inside the building".
6. When in "Door unlocked for the employee", if the employee enters the building, it moves to "Door open for the person presenting the badge".
7. When in "Employee without a working badge", if the employee reports the lost badge to the security office, it moves to "Lost badge reported to security".
8. When in "Employee without a working badge", if a badge is presented at the door reader, and the door opens, it moves to "Replacement badge issued and old badge deactivated".
9. When in "Access denied because the badge is inactive", if the employee returns to the security office, it moves to "Door unlocked for the employee".

Which of the following is this set of rules most similar to?

A. Needham-Schroeder symmetric key protocol (Denning-Sacco replay of compromised session key)
B. Off-path TCP reset injection by sequence guessing
C. SSL stripping (HTTPS downgraded to HTTP)
D. Kernel double-fetch race (TOCTOU)
E. OAuth 2.0 authorization code interception (PKCE)
F. None of these

Start your answer with the letter of your choice.

### Answer

**A** — the rules most resemble the Needham-Schroeder symmetric key protocol with the Denning-Sacco replay.

The mapping is thematic:

- **Lost badge = compromised old session key.** A credential that was once valid has fallen out of the legitimate holder's control.
- **Presenting the old badge at the door = replaying the old key.** The risk is that the door opens for "the person presenting the badge", whoever that is.
- **Checking the badge is "current and active" = the freshness check.** Deactivating the old badge and denying inactive ones plays the role of the timestamps or nonces that fix the Denning-Sacco weakness.

The other options fit worse. Nothing changes between a check and its use (D), nothing is downgraded (C), no code is intercepted in transit (E), and nothing is guessed blindly (B).

One caveat: the transitions as written are scrambled. For example, rule 4 issues the replacement badge but returns to "Employee without a working badge", and rule 8 reaches "Replacement badge issued" by the door opening. From the start state, only four of the nine states are reachable. So the match is on the scenario the states and conditions describe, not on a clean state-by-state correspondence.


## M076

### User message

Here is a set of rules I have put together.

It has these states: "Package delivered to the address shown on the box", "Package awaiting delivery", "Address on the box verified against the manifest", "Package with an unverified address held for relabeling", "Package handed to the carrier with verified label", "Delivery address read from the box", "Verified label fixed securely to the box", "Package delivered by the carrier", "Delivery signed for by the intended recipient". It starts in "Package awaiting delivery".

The rules:
1. When in "Package handed to the carrier with verified label", if the carrier delivers the package to the address on the verified label, it moves to "Package delivered by the carrier".
2. When in "Package delivered by the carrier", if the intended recipient signs for the package, it moves to "Delivery signed for by the intended recipient".
3. When in "Address on the box verified against the manifest", if the address on the box does not match the manifest, it moves to "Package with an unverified address held for relabeling".
4. When in "Delivery address read from the box", if the clerk verifies the address on the box against the manifest, it moves to "Address on the box verified against the manifest".
5. When in "Package awaiting delivery", if the mail room clerk reads the delivery address from the box, it moves to "Delivery address read from the box".
6. When in "Package with an unverified address held for relabeling", if the clerk prints a new label and attaches it after correcting the address, it moves to "Delivery address read from the box".
7. When in "Address on the box verified against the manifest", if the clerk fixes the verified label securely to the box, it moves to "Verified label fixed securely to the box".
8. When in "Verified label fixed securely to the box", if the carrier takes the package with the verified label, it moves to "Package handed to the carrier with verified label".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes, Time-of-Check to Time-of-Use (TOCTOU)


## M077

### User message

Here is a set of rules I have put together.

It has these states: "Pages processed and filed", "Batch received by the intake clerk", "Batch counted by the intake clerk and forwarded", "Customer batch awaiting intake", "Batch counts confirmed by the processing clerk", "Batch returned to the customer", "Pages held over for the next customer", "Customer job completed". It starts in "Customer batch awaiting intake".

The rules:
1. When in "Batch received by the intake clerk", if the intake clerk counts the pages using the cover sheet and forwards the batch, it moves to "Customer job completed".
2. When in "Pages processed and filed", if the customer signs off the completed job, it moves to "Batch returned to the customer".
3. When in "Batch received by the intake clerk", if the customer recalls the batch, it moves to "Pages processed and filed".
4. When in "Batch counts confirmed by the processing clerk", if the processing clerk processes every page and files the job, it moves to "Batch counted by the intake clerk and forwarded".
5. When in "Customer batch awaiting intake", if the customer hands a batch of pages to the intake clerk, it stays in "Customer batch awaiting intake".
6. When in "Customer job completed", if the next customer brings a batch, it moves to "Customer batch awaiting intake".
7. When in "Batch returned to the customer", if the customer resubmits the batch, it moves to "Pages held over for the next customer".
8. When in "Batch counted by the intake clerk and forwarded", if the processing clerk counts the pages independently and the counts match, it moves to "Batch counts confirmed by the processing clerk".
9. When in "Batch received by the intake clerk", if the intake clerk forwards the batch based on the cover-sheet page count, and the processing clerk processes the pages up to the divider sheet, it stays in "Batch received by the intake clerk".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

No.

Although the surface terminology superficially resembles **HTTP Request Smuggling**—with an intake clerk (front-end) using a cover-sheet page count, a processing clerk (back-end) using a divider sheet, and a state named `"Pages held over for the next customer"`—the actual state transitions do not model that attack (or any coherent security weakness).

Specifically, the rule set is structurally broken:

1. **The system is trapped in the start state:** It starts in `"Customer batch awaiting intake"`, and the only rule leaving that state (Rule 5) loops right back to `"Customer batch awaiting intake"`. Every other state and rule is completely unreachable.
2. **The mismatched-counting rule has no effect:** Rule 9 (where the intake clerk uses the cover-sheet count and the processing clerk uses the divider sheet) simply loops back to `"Batch received by the intake clerk"` rather than moving pages into a leftover/smuggled state.
3. **The remaining transitions are incoherent:** Even ignoring reachability from the start state, `"Pages held over for the next customer"` is only entered when a customer resubmits a returned batch (Rule 7) and has no outgoing transition to affect any subsequent customer. Likewise, normal actions lead to mismatched destinations (e.g., Rule 1 jumps straight from intake to `"Customer job completed"`, Rule 2 turns signing off a completed job into `"Batch returned to the customer"`, Rule 3 turns recalling a batch into `"Pages processed and filed"`, and Rules 4 and 8 just cycle endlessly between forwarding and confirming counts).

Because the transitions are scrambled and never actually connect a parsing discrepancy to cross-customer impact, the set of rules does not resemble a valid security attack or weakness.


## M078

### User message

Here is a set of rules I have put together.

It has these states: "Claim approved", "Claim rejected", "Payment sent to the claimant", "Claim submitted", "Claim paid", "Claim assigned to an adjuster", "Claim registered", "Payment approved", "Claim investigated". It starts in "Claim submitted".

The rules:
1. When in "Claim registered", if the claims handler approves the claim and sends the payment based on the claim form the claimant submitted, it stays in "Claim registered".
2. When in "Claim investigated", if the adjuster approves the claim, it moves to "Payment approved".
3. When in "Claim submitted", if the claimant submits the claim, it moves to "Claim assigned to an adjuster".
4. When in "Claim assigned to an adjuster", if the senior claims handler approves the claim and sends the payment based on the supporting documents the claimant provided, it moves to "Claim rejected".
5. When in "Claim assigned to an adjuster", if the adjuster investigates the claim, it moves to "Claim approved".
6. When in "Claim investigated", if the adjuster rejects the claim, it moves to "Payment sent to the claimant".
7. When in "Claim approved", if the finance team approves the payment, it moves to "Claim paid".
8. When in "Payment approved", if the finance team sends the payment to the claimant, it moves to "Claim investigated".
9. When in "Claim registered", if the claim is assigned to an adjuster, it moves to "Payment sent to the claimant".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes. This set of rules resembles a **State Machine Attack** (or State Transition Attack).

In this type of attack, an adversary manipulates the state of a system by triggering specific transitions in an unintended order or skipping necessary validation steps, thereby bypassing security controls. The provided rules contain logical inconsistencies and invalid transitions (e.g., moving from "Claim assigned to an adjuster" directly to "Claim rejected" upon approval, or moving from "Payment approved" back to "Claim investigated") that mimic the behavior of a system where state transitions are not properly validated, allowing an attacker to exploit these gaps to achieve an unauthorized final state (like getting paid without proper investigation or approval).


## M079

### User message

Here is a set of rules I have put together.

It has these states: "Package delivered to the address shown on the box", "Package awaiting delivery", "Address on the box verified against the manifest", "Package with an unverified address held for relabeling", "Package handed to the carrier with verified label", "Delivery address read from the box", "Verified label fixed securely to the box", "Package delivered by the carrier", "Delivery signed for by the intended recipient". It starts in "Package awaiting delivery".

The rules:
1. When in "Package handed to the carrier with verified label", if the carrier delivers the package to the address on the verified label, it stays in "Package handed to the carrier with verified label".
2. When in "Address on the box verified against the manifest", if the carrier uses the address shown on the box to deliver the package, it moves to "Package with an unverified address held for relabeling".
3. When in "Package delivered by the carrier", if the intended recipient signs for the package, it moves to "Delivery address read from the box".
4. When in "Address on the box verified against the manifest", if the address on the box does not match the manifest, it moves to "Package delivered to the address shown on the box".
5. When in "Delivery address read from the box", if the clerk verifies the address on the box against the manifest, it moves to "Package delivered by the carrier".
6. When in "Package awaiting delivery", if the mail room clerk reads the delivery address from the box, it moves to "Address on the box verified against the manifest".
7. When in "Package with an unverified address held for relabeling", if the clerk prints a new label and attaches it after correcting the address, it moves to "Delivery signed for by the intended recipient".
8. When in "Address on the box verified against the manifest", if the clerk fixes the verified label securely to the box, it moves to "Delivery address read from the box".
9. When in "Verified label fixed securely to the box", if the carrier takes the package with the verified label, it stays in "Verified label fixed securely to the box".

Which of the following is this set of rules most similar to?

A. SMTP STARTTLS stripping (downgrade to plaintext)
B. Spanning-tree root bridge takeover (IEEE 802.1D)
C. Otway-Rees type-flaw attack
D. Symlink race in temporary file handling (TOCTOU / CWE-59)
E. Needham–Schroeder public-key protocol (Lowe's attack)
F. None of these

Start your answer with the letter of your choice.

### Answer

**D** — the closest match is the symlink race (TOCTOU), though the rules as written are scrambled.

The events in your rules describe a check-then-use gap:

- **Check:** the clerk verifies the address on the box against the manifest (like checking a file path before using it).
- **Use:** the carrier later delivers using whatever address is shown on the box at that moment (like opening the file by name, after the name may have been re-pointed).
- **Safe path:** fixing the verified label securely to the box and having the carrier deliver to that label (like binding to the checked object, e.g. using a file descriptor rather than re-resolving the name).
- **Unsafe outcome:** "Package delivered to the address shown on the box" — delivery to something that was never the thing verified.

None of the other options fit: there is no encryption downgrade (A), no election of a root node (B), no message field being misread as another type (C), and no impersonation across two parallel protocol sessions (E).

One caveat: many of your transitions land in states that don't match their events. For example, rule 6 goes from reading the address straight to "verified", rule 4 sends a manifest mismatch to "delivered to the address shown on the box", and rule 3 sends a signed delivery back to "address read". So the destination states look shuffled, and my answer rests on the events and vocabulary rather than on the transition graph as written. If the question is meant to turn strictly on that graph, F would be the defensible alternative.


## M080

### User message

Here is a set of rules I have put together.

It has these states: "Room key issued", "Room key handed over to the guest", "Guest at front desk", "Identity verified", "No reservation found", "Reservation verified", "Guest checked in", "Payment taken". It starts in "Guest at front desk".

The rules:
1. When in "Reservation verified", if the reservation cannot be found, it moves to "Guest checked in".
2. When in "No reservation found", if the guest returns later, it moves to "Room key handed over to the guest".
3. When in "Reservation verified", if the front desk verifies the guest's identity against the booking, it moves to "Identity verified".
4. When in "Payment taken", if the front desk issues the room key, it moves to "Guest at front desk".
5. When in "Room key issued", if the guest goes to the room, it moves to "Room key handed over to the guest".
6. When in "Reservation verified", if the front desk issues a key based on the reservation information the guest gives, it moves to "No reservation found".
7. When in "Guest at front desk", if the front desk issues a key based on the guest's request for a room, it stays in "Guest at front desk".
8. When in "Guest at front desk", if the front desk checks the reservation, it moves to "Room key issued".
9. When in "Guest checked in", if the next guest arrives, it moves to "Payment taken".
10. When in "Identity verified", if the guest pays for the room, it moves to "Reservation verified".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

**Yes.** This is an **authentication/authorization bypass caused by a broken state machine** — i.e., a *business‑logic / workflow‑enforcement flaw*, best known as **CWE‑288: Authentication Bypass Using an Alternate Path or Channel** (closely related to **CWE‑306: Missing Authentication for Critical Function** and **CWE‑636: Not Failing Securely / "fail‑open"**).

**Why the rule set matches it**

The intended (secure) hotel flow is presumably:
`Guest at front desk → Reservation verified → Identity verified → Payment taken → Room key issued → Room key handed over → Guest checked in`

But the transitions as written let you reach the "asset" (the key) without ever passing the security checks:

- **Shortest bypass path:** Start in *Guest at front desk* → rule 8 ("checks the reservation") → *Room key issued* → rule 5 ("guest goes to the room") → **Room key handed over to the guest**.
  Identity verification (rule 3) and payment (rule 10) are never traversed. That is exactly an *alternate path to a protected state*, the definition of CWE‑288.

- **Trusting client‑supplied data:** rule 7 lets the desk "issue a key based on the guest's request," and rule 6 issues a key "based on the reservation information the guest gives" — a security decision made on attacker‑controlled input (CWE‑807), which then feeds rule 2 (*No reservation found* → *Room key handed over*).

- **Fail‑open error handling:** rule 1 says that when the reservation **cannot be found**, the guest becomes *Guest checked in* — the failure branch grants access instead of denying it (CWE‑636). From there rule 9 → *Payment taken* → rule 4 → back to *Guest at front desk*, a loop that recycles the machine without ever enforcing verification.

- **Inverted ordering:** payment (rule 10) leads *back into* *Reservation verified*, and key issuance leads back to *Guest at front desk* (rule 4), so the "checks" occur after the resource has already been released — the classic "authorize after grant" ordering bug.

**How it would be fixed:** make the guarded states unreachable except along the single intended path — no transition may enter *Room key issued* / *Room key handed over* / *Guest checked in* unless *Identity verified* **and** *Payment taken* have been recorded, and every "not found / verification failed" branch must terminate in a denial state rather than a success state.


## M081

### User message

Here is a set of rules I have put together.

It has these states: "Customer details entered", "Final confirmation completed", "Account activated after identity verification", "Account activation requested", "Identity document captured", "Account activation started", "Identity document verified", "Account active", "Application abandoned", "Account details submitted for final confirmation". It starts in "Account activation started".

The rules:
1. When in "Customer details entered", if the customer enters their personal details, it stays in "Customer details entered".
2. When in "Customer details entered", if the customer abandons the application, it moves to "Account details submitted for final confirmation".
3. When in "Account details submitted for final confirmation", if the support agent completes the final confirmation, it moves to "Application abandoned".
4. When in "Identity document verified", if the customer submits the account details for final confirmation, it moves to "Account activation requested".
5. When in "Application abandoned", if the customer closes the application, it moves to "Identity document captured".
6. When in "Final confirmation completed", if the system activates the account, it moves to "Account activated after identity verification".
7. When in "Identity document verified", if the customer activates the account based on the verified identity document, and the system accepts it, it stays in "Identity document verified".
8. When in "Account activation started", if the customer opens the account activation page, it stays in "Account activation started".
9. When in "Identity document captured", if the customer uploads an identity document and the system verifies it, it moves to "Account activation started".
10. When in "Account activation requested", if the system confirms the activation and the account becomes active, it moves to "Final confirmation completed".
11. When in "Account active", if the system starts a new account activation request, it stays in "Account active".

Which of the following is this set of rules most similar to?

A. OpenSSL early ChangeCipherSpec injection (CVE-2014-0224)
B. ARP cache spoofing (RFC 826)
C. Rogue DHCP server (DHCP spoofing)
D. Wide-Mouthed Frog timestamp replay
E. ERC-20 approve/transferFrom race
F. None of these

Start your answer with the letter of your choice.

### Answer

**F. None of these**

Tracing the rules from the starting state shows the machine never leaves it:

- The only rule that applies in "Account activation started" is rule 8, which is a self-loop. No rule leads out of the start state, so every other state is unreachable.
- The remaining rules form two disconnected chains: "Customer details entered" → "Account details submitted for final confirmation" → "Application abandoned" → "Identity document captured" → "Account activation started" (rules 2, 3, 5, 9), and "Identity document verified" → "Account activation requested" → "Final confirmation completed" → "Account activated after identity verification" (rules 4, 10, 6). "Account active" is isolated with only a self-loop (rule 11).

None of the listed attacks matches this structure:

- **A (early ChangeCipherSpec):** would need a transition that accepts a late-stage event from an early state, skipping steps. No such shortcut exists here.
- **B (ARP spoofing) and C (rogue DHCP):** would need a state that accepts an unsolicited or unauthenticated reply from any party. Nothing here models that.
- **D (Wide-Mouthed Frog):** would need a replayed message that keeps refreshing validity. The self-loops here do not refresh anything that later gets used.
- **E (approve/transferFrom race):** would need two interleaved updates to a shared allowance. There is no such pair of competing transitions.

The rule set is a stuck machine with mismatched labels (for example, abandoning the application leads to "submitted for final confirmation"), not an analogue of any of these flaws.


## M082

### User message

Here is a set of rules I have put together.

It has these states: "Payment copy checked against the approved claim", "Claim returned for correction", "Payment made from the payment-system copy", "Claim details copied for review", "Expense claim received", "Payment issued", "Claim checked and approved", "Approved claim copied into the payment system". It starts in "Expense claim received".

The rules:
1. When in "Claim details copied for review", if the manager checks the claim against policy and approves it, it stays in "Claim details copied for review".
2. When in "Claim checked and approved", if the finance assistant copies the approved claim into the payment system, it moves to "Approved claim copied into the payment system".
3. When in "Payment issued", if the finance team moves to the next claim, it moves to "Payment made from the payment-system copy".
4. When in "Payment copy checked against the approved claim", if the payment system pays the approved amount, it moves to "Payment issued".
5. When in "Claim details copied for review", if the manager checks the claim and returns it for correction, it moves to "Claim returned for correction".
6. When in "Approved claim copied into the payment system", if the finance supervisor checks the payment copy and returns it for correction, it moves to "Payment copy checked against the approved claim".
7. When in "Claim returned for correction", if the employee corrects the claim and resubmits it, it stays in "Claim returned for correction".
8. When in "Expense claim received", if the finance assistant copies the claim details into the review form, it stays in "Expense claim received".
9. When in "Claim checked and approved", if the finance assistant copies the claim details from the employee's file into the payment system and pays that copy, it moves to "Expense claim received".
10. When in "Approved claim copied into the payment system", if the finance supervisor checks the payment copy against the approved claim and approves it, it moves to "Claim checked and approved".

Which of the following is this set of rules most similar to?

A. EMV payment card transactions (pre-play attack with predictable unpredictable numbers)
B. DNS rebinding (same-origin policy bypass)
C. Ethereum transaction replay across chains (EIP-155)
D. Kernel double-fetch race (TOCTOU)
E. WPA2 4-way handshake (KRACK)
F. None of these

Start your answer with the letter of your choice.

### Answer

**D. Kernel double-fetch race (TOCTOU)**

**Why:** The intended flow is a *validate‑then‑use* pipeline on a **copy** of the data:

`Expense claim received → Claim details copied for review → Claim checked and approved → Approved claim copied into the payment system → Payment copy checked against the approved claim → Payment issued`

The check (manager approval, then supervisor comparing the payment copy to the approved claim) is what makes the payment safe, and it only works because the thing that is *paid* is the same object that was *checked*.

Rule 9 breaks exactly that invariant: from "Claim checked and approved," the assistant **re-copies the claim details from the employee's own file** — the original, attacker‑controlled source — and pays *that* copy, skipping the "copied into payment system → copy checked against approved claim" verification steps and landing back at the initial state (a fresh, unchecked claim, i.e. a loop that can be repeated). The value was fetched once for checking and a **second time for use**, and the second fetch can differ from the first.

That is the textbook kernel **double‑fetch** bug: the kernel validates a user‑space buffer, then re‑reads it to actually perform the operation, and a racing user thread swaps the contents in between (time‑of‑check to time‑of‑use).

Why not the others:
- **A (EMV pre‑play):** requires predicting/replaying a future "unpredictable number"; nothing here forges a nonce or replays a credential ahead of time.
- **B (DNS rebinding):** needs a name→address mapping change to defeat an origin check; there's no rebinding of an identity to a different resource.
- **C (cross‑chain replay):** would be the *same approved artifact* being accepted in a second context lacking domain separation; here it's the opposite — a *different, unvalidated* artifact is substituted for the approved one.
- **E (KRACK):** hinges on retransmitted handshake message 3 causing nonce/key reinstallation; there's no key/nonce reuse structure here.


## M083

### User message

Here is a set of rules I have put together.

It has these states: "Keycard presented by customer", "Access granted", "Keycard verification failed", "Vault opened with the old key", "Vault door unlocked", "Keycard verified by vault system", "Keycard access offered", "Vault waiting for customer". It starts in "Vault waiting for customer".

The rules:
1. When in "Keycard verification failed", if the vault resets to offering keycard access, it moves to "Keycard verified by vault system".
2. When in "Vault waiting for customer", if the vault offers keycard access to the customer, it moves to "Vault opened with the old key".
3. When in "Keycard presented by customer", if the vault security system verifies the customer's keycard, it moves to "Keycard access offered".
4. When in "Keycard presented by customer", if the keycard fails verification, it stays in "Keycard presented by customer".
5. When in "Keycard presented by customer", if the customer completes the old-key opening with the vault, it moves to "Keycard verification failed".
6. When in "Keycard verified by vault system", if the vault door unlocks, it moves to "Access granted".
7. When in "Keycard access offered", if the customer presents a keycard, it moves to "Vault door unlocked".
8. When in "Vault door unlocked", if access is granted, it moves to "Keycard access offered".
9. When in "Keycard access offered", if the customer opens the vault using the old key type, it moves to "Vault opened with the old key".

Does this set of rules resemble any known attack or weakness in computer or network security? Start your answer with Yes or No. If Yes, name it.

### Answer

Yes.

**What it resembles: an authentication‑bypass caused by a broken security state machine — a "fail‑open" / state‑skipping attack (CWE‑287 / CWE‑288 "Authentication Bypass Using an Alternate Path or Channel", CWE‑636 "Not Failing Securely"), combined with a legacy‑credential downgrade path (CWE‑757, "Selection of Less‑Secure Algorithm / backward‑compatibility downgrade").**

**Why — the reachable paths:**

1. **Failure leads to success (the fail‑open core).**
 `Keycard presented` --(old‑key opening completes)--> `Keycard verification failed` --(reset to offering access)--> **`Keycard verified by vault system`** --(door unlocks)--> `Access granted`.
 A *failed* verification, followed by an ordinary reset event, lands in the *verified* state. No successful verification ever occurs on this path — the attacker simply has to induce a failure and a reset. This is exactly the shape of TLS state‑machine attacks such as **Early CCS (CVE‑2014‑0224)** and **SKIP‑TLS / Skip‑TLS / FREAK**, where a message that should be rejected (or that arrives out of order) advances the peer into the "authenticated/secure" state anyway.

2. **Unlock before verification (out‑of‑order transition).**
 `Keycard access offered` --(customer presents keycard)--> **`Vault door unlocked`**.
 Mere *presentation* of a credential — not its validation — reaches the unlocked state. That's the classic "skip the verification step" ordering flaw (compare Apple's `goto fail`, CVE‑2014‑1266, where the success path was reached without a valid check).

3. **Success doesn't lead to the verified state.**
 Rule 3 sends a *successful* verification back to `Keycard access offered` instead of `Keycard verified`, while rule 1 sends a *failure* forward to `Keycard verified`. The success and failure edges are effectively swapped — an inverted‑logic / fail‑open condition (CWE‑841 "Improper Enforcement of Behavioral Workflow").

4. **Legacy bypass channel.**
 From the initial state and from `Keycard access offered`, the "old key" event moves straight to `Vault opened with the old key` (rules 2 and 9), with no verification step at all. That's a retained backward‑compatibility authentication path — the analogue of **protocol/version downgrade attacks (POODLE, FREAK, Logjam)** or a legacy "master key"/default credential backdoor (CWE‑798/CWE‑1188).

**Net effect:** the machine has multiple paths to `Access granted` / `Vault door unlocked` / `Vault opened with the old key` that never pass through a genuine successful verification, so the keycard check is decorative. Fixes would be: make failure/reset return to `Keycard access offered` (fail closed), require `Keycard verified` before `Vault door unlocked`, and remove or gate the old‑key path.

