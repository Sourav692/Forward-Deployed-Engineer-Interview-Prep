# I04 session interview practice

Attempt these after the independent lab. Use the session tests and observed trace as evidence. These are authored practice questions, not attributed employer questions. Allow approximately 20 minutes across explanation, diagnosis, and the coding discussion.

For the pilot, answer the original questions first. The facilitator then selects one transfer question without showing its answer. Record whether you needed a hint or reference access. The 20-minute allowance is provisional. Record any overrun. The remaining transfer questions are optional follow-up practice.

## I-Q05: Mechanism

Objectives: I04-A.

Explain durable document identity, revision identity, and content fingerprint using a changed ticket and an unchanged timestamp-only export.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): A durable record changes only its title, then only its export timestamp. Which of the three identities changes at each step?

## I-Q12: Debugging

Objectives: I04-B.

Identical support text appears under two tenants and an administrator ACL. Diagnose a text-only identity policy and show how a fixture detects it.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): The new ACL adds audit access. Does the new scoped ID revoke an old support-only entry already in an index?

## I-Q18: Tradeoff

Objectives: I04-A/B.

Choose a revision policy when source IDs exist, then explain what can be guaranteed for a note with no source ID. State when similarity can justify review.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): Two receipts have the same revision and source URI but different export metadata. Can input reversal change canonical metadata without breaking ID stability?

## I-Q23: Coding

Objectives: I04-A/B.

Canonicalize ACL order without merging different principal sets. Add a duplicate export URI and preserve its lineage while keeping the canonical revision count stable.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): Add one new same-revision export carrying a nested export_batch field. Demonstrate that its metadata survives and that modifying the returned metadata does not mutate input.
