# Document Review Copilot — Case Brief (Interview Format)

> **The case in one line:** a copilot that compares permitted documents with the governing rule, cites every supported fact, keeps every gap visible and leaves the decision with a named human.

## 30-Second Cheat Sheet

- **The product:** a person compares documents with **requirements**; the copilot finds facts, links them to **source passages**, flags **missing or conflicting evidence** and prepares a **draft for review**.
- **The anchor example:** a healthcare coordinator preparing a **prior-authorisation** request for a payer.
- **Who decides:** a **named clinician** approves, edits or rejects. **External submission** is a separately authorised action.
- **The hard rule:** missing evidence stays a **gap**. It never becomes a claim that treatment happened.
- **The check before review:** confirm the software could **read the required pages and tables** at all.
- **The parser trap:** if page 7's policy table is unreadable, **stop, reprocess, validate**. More search can't restore evidence that never reached the index.
- **First release:** **internal drafts only**, PHI minimised, reviewer edits **not training data by default**.
- **Evaluate separately:** extraction accuracy, claim support, citation correctness and escalation.

---

## 1. From a document packet to a reviewable draft

### What the copilot does

- It helps a person **compare documents with a set of requirements**.
- It **finds the relevant facts** and links them to the **source passages**.
- It identifies **missing or conflicting evidence**.
- It prepares a **draft for review**.
- The output should make a decision **easier to check**, with a clear account of what the documents **do and do not support**.

### The anchor workflow: prior authorisation

| Term | Meaning |
|---|---|
| **Prior authorisation** | A request for an insurer to approve a procedure |
| **Payer** | The insurer. It publishes a **policy** describing the required evidence |
| **Request packet** | The draft request plus the supporting patient records, assembled by the coordinator |
| **Coordinator** | Assembles the packet. Prepares; does not approve |
| **Named clinician** | Checks the clinical content and **approves, edits or rejects** the draft |
| **External submission** | A **separately authorised** action, outside the draft flow |

### Other review tasks on the same approach

| Workflow | Compares |
|---|---|
| **Compliance analyst** | A communication with applicable obligations |
| **Lawyer** | Contract clauses with an approved playbook |
| **Claims processing** | Reuses evidence extraction and triage |

- Each workflow has **different rules, data permissions and decision owners**.
- **Caveat:** the healthcare example **does not validate** those other uses.

---

## 2. One request, from records to outstanding questions

> **Illustrative case:** the payer's policy requires evidence of a **previous therapy**.

1. **Ask.** The coordinator selects the patient's case and asks for an **internal draft**.
2. **Scope.** The copilot needs:
   - The records **the coordinator may access**.
   - The **policy version** applicable to the **procedure and date of service**.
3. **Extract.** It pulls the relevant facts and keeps their **page or passage references**.
4. **Compare.** It checks those facts against the policy's requirements.
5. **Gap.** No evidence of the previous therapy → that requirement is marked a **gap**.
   - It must **not** turn missing evidence into a claim that treatment occurred.
6. **Deliver.** The coordinator receives:
   - A draft with **supporting citations**.
   - A **missing-evidence list**.
   - **Unresolved conflicts**.
7. **Review.** The clinician can **follow each citation**, **request more records**, **edit** the draft or **reject** it.

### The core-idea figure, as a flow

**Check the software could read the required pages and tables → extract evidence → compare against rules → draft supported text → human approval**

- The readability check happens **before** the human review. A draft built on unread pages can't be trusted, however good it reads.

---

## 3. The design task and first release

### The task in one sentence

Design the path from **permitted documents and the applicable rule** to a **supported draft** and a **recorded human decision**, keeping **uncertainty visible** throughout.

### What you must explain

- Document **extraction**
- **Rule-version** selection
- **Evidence fields**
- **Comparisons**
- **Citation checks**
- **Escalation**

### The dangerous constraint: page 7

- Page 7 holds a **required policy table**, but the **parser** cannot read it.

> **Parser** = the software that extracts text and tables from documents.

1. **Stop** the affected review.
2. **Reprocess** the document.
3. **Validate** the corrected extraction before relying on it.

- **Why:** more search results **cannot restore evidence that never reached the index**.

### First-release boundaries

- [ ] Produces **internal drafts** only.
- [ ] **Qualified human owners** keep clinical, legal, compliance and claims decisions.
- [ ] Changing case records, sending communications and submitting externally need a **separately approved action flow**.
- [ ] **Access controls and data minimisation** apply to **PHI** and other sensitive records.
- [ ] Reviewer edits **do not become training data by default**.

> **PHI** = protected health information: health data tied to a person.

### Who it's for and what it assumes

- Engineers designing **review workflows**, or preparing for **forward-deployed, solutions or applied-AI** interviews.
- Helps to know: **APIs, parsing, retrieval and model calls**.

### How the sections divide the work

- **Design walkthrough:** develop the design.
- **Technical deep dives:** examine its mechanisms.
- **Practice** (in the full casebook): test it.
- **Quick review:** the card for the night before.

### Evaluate four things apart

- **Extraction accuracy:** did the field come out of the document?
- **Claim support:** does the draft claim follow from the evidence?
- **Citation correctness:** does the link point at the supporting passage?
- **Escalation:** did the case reach the right reviewer?
- A good result on one **does not establish** the others.

> **Soundbite:** "Extraction, support, citation and escalation each get their own gate. Passing one proves nothing about the others."

---

## Quick Recall: Lines to Say in the Interview

- "The copilot drafts; the named clinician decides."
- "Missing evidence is a gap, never a claim that treatment happened."
- "Pick the policy version for the procedure and the date of service."
- "If page 7's table is unreadable, stop, reprocess and validate. More search can't restore what never reached the index."
- "External submission is a separately authorised action, not part of the draft."
- "Reviewer edits are not training data by default."
- "The healthcare example doesn't validate the compliance or contract uses."
