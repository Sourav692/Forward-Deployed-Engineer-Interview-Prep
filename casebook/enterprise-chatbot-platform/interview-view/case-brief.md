# Enterprise Chatbot Platform — Case Brief (Interview Format)

> **The case in one line:** move shadow AI onto a governed platform staff actually choose, where every turn is re-authorised, permission-filtered, scanned and audited.

## 30-Second Cheat Sheet

- **The ask:** a **40,000-employee** company wants "our own ChatGPT", grounded in internal data with enterprise controls.
- **The real reason:** an **egress report**. Last month **6,400 staff** pasted company data into consumer AI tools.
- **The result we owe:** a **change in behaviour**. The chatbot is only the vehicle.
- **Two bars pull against each other:** **governance** (nothing leaves without an agreement we hold, live permissions on every answer) and **adoption** (first words about as fast as the free tool).
- **The design:** **buy the model**, build orchestration, connectors and governance around it.
- **The centre:** the **context assembler**, where permissions, cost, safety and quality meet.
- **Every turn:** re-authorised, retrieval filtered by **live permissions**, output **scanned for secrets**, an **audit record** written.
- **First release reads and drafts.** No writes, fine-tuning, voice, images, code execution, outside users or memory.

---

## 1. Move Shadow AI Onto a Platform the Company Governs

### The request and the reason behind it

- **Who asks:** a company of **40,000 employees**.
- **What they ask for:** "our own ChatGPT", grounded in internal data and wrapped in enterprise controls.
- **Why:** last month, **6,400 staff** reached consumer AI domains and pasted company data into them.
- The proxy logs already count this egress.

> **Egress** = data leaving the company network.

- So the result is a **change in behaviour**: AI use moves off ungoverned consumer tools onto a governed platform.
- Staff must keep what made the consumer tools appealing.
- **The chatbot is only the vehicle** for that move.

### The two bars

| Bar | What it means |
|---|---|
| **Governance** | Nothing leaves the company except under an agreement it holds. Every answer respects the asker's **live permissions**: the access rights true at the moment of the question, not at login. |
| **Adoption** | The first words of an answer appear about as quickly as in the free tool on everyone's phone. |

- **If the governed tool is slower or more irritating**, staff go back to the free one.
- Then the risk the project was funded to remove **stays in the proxy logs**.

### The design idea

- **Buy the model. Build** the orchestration, connectors and governance around it.
- **Context assembler:** the component that decides what text goes into the model's prompt for one turn. Permissions, cost, safety and quality all meet there.
- On every turn:
  - The turn is **re-authorised**.
  - Retrieval is **filtered against the asker's live permissions**.
  - The streamed output is **scanned for secrets**.
  - An **audit record** is written.

### The core idea as one flow (source figure 1)

**employee message → re-authorise the conversation → retrieve, filtered by live permissions → context assembler → model streams the answer → output scanned for secrets → reply and audit record**

- The figure is the whole case in one line: one employee message, read left to right.
- **Authorisation and permission filtering** happen before the context assembler builds anything.
- **The model streams only after that.**
- **The output scanner** reads the stream as it is produced.
- **The audit record** closes the turn.

### Key terms

| Term | Meaning |
|---|---|
| **SSO** (single sign-on) | The corporate login every employee already has |
| **ACL** (access control list) | Records who may open a document |
| **TTFT** (time to first token) | How long the user waits before the first word appears |
| **DLP** (data loss prevention) | The policy layer that classifies text and blocks or redacts what must not leave or appear |
| **Custom assistant** | A saved configuration of instructions, tools and data scopes that one employee builds and others use |

---

## 2. Follow One Turn From Question to Audit Record

> **Caveat:** this trace is **illustrative**. It uses the case's own components and the "Ask Finance" assistant from the security discussion, with a **Marketing employee** as the asker.

1. **Sign-in.** The employee is signed in through SSO. The gateway checks the session token on this request and attaches a **verified principal**: the platform's record of who is asking and which groups they belong to.
2. **Conversation check.** The conversation service checks that this principal may still use this conversation **now**. Sharing and revocation can change between turns, so a check made when the session opened doesn't count.
3. **Input scan.** The input scanner classifies the question "Q3 margin by business unit?". If it were restricted data, the turn could be blocked or rerouted to an approved backend **before anything left the company**.
4. **Quota pre-check.** The quota service checks remaining token budget and open streams **before any money is spent**. The final admission, on the real input size, follows assembly.
5. **Assembly.** Retrieval runs with the Marketing employee's permissions, **intersected** with the assistant's finance-drive scope. The intersection is **empty**, so no finance chunk, title or citation enters the context.
6. **Route and stream.** The router chooses a model by **data classification first and price second**. Tokens stream back while the output scanner reads **overlapping windows** of the stream.
7. **Answer.** The employee sees "nothing found that you have access to", with an **empty citation list** that explains why.
8. **Close.** The turn is saved with its status, citations, token counts and route. Usage is recorded and an audit event is appended. **If the audit write fails, the turn fails.**

### Where humans sit

- **No person approves each turn.** Human responsibility sits elsewhere:
  - **Department admins** publish assistants after review.
  - **Legal** approves discovery searches with a case reference.
  - **Security** signs off egress before each rollout phase.

---

## 3. What You Need to Design

### The task

- Design the platform **end to end at interview depth**, starting from the **two bars**.
- Be ready for follow-ups on:
  - Build versus buy
  - Sizing on open streams and token quotas
  - Permission-aware retrieval
  - Output scanning
  - Prompt injection
  - Provider failover

### What it assumes you know

- Retrieval-augmented generation (**RAG**, answering from retrieved documents)
- Streaming responses from a large language model (**LLM**)
- Access control through SSO and role-based permissions

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** engineering interviews.
- Especially a round where a customer asks for an **internal assistant**, an **enterprise copilot** or "our own ChatGPT".

### What the first release leaves out

The first release **reads and drafts**. It doesn't:

- Write to systems of record
- Fine-tune on company data
- Offer voice, images or code execution
- Serve people outside the company
- Remember across conversations

> **Caveat:** all traffic, latency, cost and phase figures are the source's **planning assumptions** for this case, **not measurements from a deployment**. Where the source marks a figure as invented to show a format, the casebook says so.

### How to work the case

- Work through the walkthrough in order.
- Then attempt the Practice section in the full casebook without looking back, and compare with its worked answers.
- The **level calibration** in the full casebook's Practice section is worth rereading the night before an interview.

---

## Quick Recall: Lines to Say in the Interview

- "The ask is a ChatGPT clone. The result is moving 6,400 people off consumer AI tools."
- "I hold two bars together: nothing leaves without an agreement we control, and time to first token near the free tool."
- "If the governed tool is slower, staff go back to the free one and the risk stays in the proxy logs."
- "Buy the model, build the orchestration, connectors and governance."
- "The context assembler is where permissions, cost, safety and quality meet."
- "Every turn is re-authorised, filtered by live permissions, scanned and audited."
- "If the audit write fails, the turn fails."
- "The first release reads and drafts. No writes, no fine-tuning, no memory."
