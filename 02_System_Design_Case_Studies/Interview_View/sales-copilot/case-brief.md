# Sales Copilot — Case Brief (Interview Format)

> **The case in one line:** prepare an account executive for a meeting from records they may see, and never let an invented promise, a forbidden record or an unapproved CRM write leave the system.

## 30-Second Cheat Sheet

- **The slice:** one part of the sales loop. Prepare an **account executive (AE)** for a meeting, then perhaps a **follow-up email** and a **CRM update**.
- **Five outputs:** account summary, opportunity risks, discovery questions, email draft, suggested CRM updates.
- **Different consequences:** reading a brief is **assistance**; sending a draft or changing an opportunity can create a **commitment**.
- **The failure that matters:** an invented **security certification**, an unapproved **discount**, or a record from a **peer's territory**. A ten-minute saving doesn't pay for any of them.
- **Two gates:** **identity and territory** are checked before evidence is fetched; **claim approved?** is checked after generation.
- **The dangerous constraint (twofold):** the rep never sees a record they may not access, and **no unapproved claim or unapproved CRM write** leaves the system.
- **Timings and thresholds** in the source are **example design targets**, not results measured by this prototype.

---

## 1. Prepare for an account meeting without inventing a promise

### The sales loop and where this case sits

- A **sales process** runs from "we might sell" to "the deal is won or lost".
  - Find a company → book a meeting → learn their pain → send a proposal → negotiate → update the CRM → close.
- **In scope:** preparing the AE for a meeting, then perhaps a follow-up email and a CRM update.
- **Out of scope:** prospecting, legal review and billing.

### The terms that carry the case

| Term | Meaning |
|---|---|
| **CRM** | Customer relationship management: the sales system of record, such as Salesforce or HubSpot |
| **Account** | A customer company held in the CRM |
| **Opportunity** | A deal in progress |
| **Contacts, activities** | The people at the account and the logged calls, emails and meetings |
| **AE (account executive)** | The salesperson who owns the deal |

### What the AE wants before the meeting

1. An **account summary**
2. The **opportunity risks**
3. **Discovery questions** to ask
4. An **email draft**
5. **Suggested CRM updates**

### Why the outputs aren't equal

- **Reading a brief** is assistance. Nothing leaves the system.
- **Sending a draft** or **changing an opportunity** can create a commitment.
- A ten-minute saving is **worthless** if the draft:
  - invents a **security certification**,
  - promises an **unapproved discount**, or
  - shows the rep a record from a **peer's territory**.

---

## 2. Follow Sara through one meeting

**The setup:** Sara's calendar says she meets **Acme tomorrow**. The source traces her end to end.

1. **Overnight:** a scheduled job packs her Acme brief, built with **only the records Sara is allowed to see**.
2. **Morning:** she opens the copilot and asks for the summary, the risks, discovery questions, a draft email and suggested CRM fields.
3. **Route and fetch:** the system checks who she is and picks a path:
   - the **cached brief**,
   - a **structured lookup** for a number,
   - a **search over call notes**, or
   - a **short bounded agent**.
   It fetches only evidence she may see.
4. **Recheck, then write:** it checks her permissions **again on current attributes**. Only then does the model write, **citing that evidence**.
5. **Claims:** if she wants an email mentioning a **discount** or a **certification**, anything not on the **approved claims sheet** is blocked.
6. **CRM change:** she **previews the exact fields**, clicks approve, and the change is **written once**.

> **The loop in one line:** prepare, ask, prove it from her data, don't invent claims, don't write to the CRM until she says yes.

### The core idea as one path (the source figure)

**rep asks → check identity and territory → fetch allowed evidence → cited answer or draft → claim approved?**
- **Yes** → show the result to the rep.
- **No** → block the claim.

- **"Check identity and territory"** sits **before** any evidence is fetched, so the model never sees a record Sara can't.
- **"Claim approved?"** sits **after** generation, so a fluent draft still can't carry an unapproved claim.
- A **customer usage pilot** can inform an internal discussion without becoming a marketing promise.
  - A polished sentence doesn't change its approval status.

> **Soundbite:** "The two decision points are the whole safety story in miniature: identity before evidence, claim approval after generation."

---

## 3. What you need to design

### The task in one sentence

Design a **permission-aware sales copilot** that:

- builds the account brief **before the meeting, as the rep**,
- answers from evidence the rep **may currently see**, and
- **previews every proposed write**.

### The dangerous constraint (twofold)

1. The rep must **never see a record they may not access**.
2. **No unapproved claim** and **no unapproved CRM write** may leave the system.

### By the end you should be able to

- Explain the system **end to end**.
- Answer follow-ups on:
  - Source authority
  - Permission fidelity
  - Routing
  - Claims
  - Write-back
  - Failure modes
  - Latency
  - Evaluation and rollout

### Who owns which boundary

| Person | Owns |
|---|---|
| **Representative (AE)** | Outgoing drafts; approves their own CRM changes |
| **Sales manager** | Approves high-risk drafts and writes above the threshold |
| **Sales operations** | CRM data and sharing rules |
| **Security** | Signs off each source and each write tool |
| **Executive sponsor** | Measures preparation time and seller adoption |

### Day one excludes

- [ ] Sending email **autonomously**
- [ ] CRM writes **without a previewed approval**
- [ ] Prices or discounts **outside policy**
- [ ] **Lead scoring** or ranking
- [ ] Access **outside the representative's territory**
- [ ] **Long-term customer memory** beyond the CRM record

### What it assumes you know

- Retrieval: **keyword, embedding and hybrid** search
- **CRM permission models**
- **LLM (large language model) agents**
- Basic **cloud architecture**

> **Caveat:** the source's timings and thresholds are **example design targets**, not results measured by this prototype.

### How the sections divide the work

- **Design walkthrough:** the interview answer, in order.
- **Technical deep dives:** permissions, records, failure, the regression incident and the latency pivot.
- **Practice** (in the full casebook): self-checks, follow-ups, trade-offs, level calibration and the two pivots.
- **Quick review:** the card for the night before.

---

## Quick Recall: Lines to Say in the Interview

- "Reading is assistance; sending a draft or changing an opportunity can create a commitment."
- "Identity and territory are checked before any evidence is fetched."
- "A fluent draft still can't carry an unapproved claim."
- "Prepare, ask, prove it from her data, don't invent claims, don't write until she says yes."
- "The rep never sees a record they can't access, and no unapproved claim or write leaves the system."
- "A ten-minute saving is worthless if the draft invents a certification."
- "The numbers here are example design targets, not measured results."
