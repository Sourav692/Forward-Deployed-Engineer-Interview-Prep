# Enterprise Coding Assistant — Case Brief (Interview Format)

> **The case in one line:** an IDE coding assistant that completes code before the next keystroke and never builds a suggestion from code the developer may not read.

## 30-Second Cheat Sheet

- **The product:** an AI assistant inside developers' **IDEs** that offers inline **ghost text** and helps on request (explain, tests, bug fix, refactor).
- **Constraint 1, speed:** a completion must arrive inside **300 ms at p95**, before the next keystroke.
- **Constraint 2, permissions:** it must respect the code host's **ACL**. A suggestion from a repository the developer can't clone is a **leak**, even when the code is correct.
- **The design in one sentence:** use a **tiny permitted context**, suggest fast, and **validate or stay silent**.
- **The important branch is "show nothing":** a late suggestion is useless, and an unvalidated one may invent an API or paste a credential.
- **Two lanes:** fast inline completion on a **small model** (~200 ms), slower explain and test help on a **larger model**.
- **Design first:** the **context funnel** and the **latency budget**. Never send the whole repository to a large model.
- **The framing:** a coding assistant is a **context-engineering problem** before it is a model problem.

---

## 1. Complete Code Before the Next Keystroke

### The product

- A company wants an AI coding assistant inside its developers' **integrated development environments (IDEs)**, the editors where they write code.
- It does **two jobs**:
  1. **Inline completions** as the developer types, shown as grey **"ghost text"** that a single key accepts.
  2. **Help on request:** explaining a function, writing tests, fixing a bug or refactoring.

### Two constraints that pull against each other

1. **Speed.**
   - A completion has to arrive **before the developer's next keystroke**.
   - The budget is **300 milliseconds at p95**.
2. **Private repository permissions.**
   - The code host (GitHub or GitLab, for example) records which repositories each person may read in an **ACL**.
   - A suggestion built from a repository the developer **cannot clone is a leak**, even when the code it produces is correct.

> **p95** = 95% of requests finish within that time.
> **ACL (access control list)** = the list of who is allowed to see or change a thing.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **IDE** | The editor where developers write code (VS Code, IntelliJ, Visual Studio) |
| **Ghost text** | The grey inline suggestion a single key accepts |
| **Code host** | The system holding the repositories and their permissions, such as GitHub or GitLab |
| **ACL** | The code host's record of which repositories each person may read |
| **p95** | The latency 95% of requests finish within |
| **Leak** | A suggestion built from a repository the developer can't clone, even if the code is correct |

### The design in one sentence

- **Use a tiny permitted context, suggest fast, and validate or stay silent.**

The source's core-idea figure, as one decision:

**keystroke → small permitted context → cache hit or authorised retrieval → small model completion → passes validation?**
- **Yes** → shown in the editor.
- **No** → **nothing is shown**.

### Why "show nothing" is the important branch

- A **late** suggestion is useless: the developer has already typed past it.
- An **unvalidated** suggestion may **invent an API** or **paste a credential**.
- **Silence costs the developer nothing.** A wrong or leaked suggestion costs trust or causes a security incident.

---

## 2. Follow One Keystroke from Alex's Editor

The source traces the design through **Alex, an intern typing in a private repository**. Each check appears before the component that performs it is named.

1. **Keystroke.**
   - Alex types.
   - The system already knows **Alex's identity** and what the code host says Alex may read.
2. **Tiny context.**
   - It takes the **cursor position**, the **current file** and its **imports**.
   - It does **not** take the whole company's code.
3. **Scoped lookup.**
   - It checks a **cache**, or retrieves snippets, **only inside Alex's ACL**.
   - The permission is **checked again** just before anything reaches the model.
4. **Fast model.** A small model streams a short completion in about **200 ms**, inside the **300 ms** total.
5. **Gate.**
   - A bounded validation step rejects **known invalid symbols**, **detected secrets** and **prohibited public-code matches**.
   - These checks **reduce risk**. They don't prove complete correctness or licence compatibility.
   - If the request **times out**, or Alex has **edited the buffer** since it began, Alex sees **nothing**.
6. **Feedback.** Whether Alex accepts is **logged**, but the **source code itself is not kept**.

### The other path: "explain this"

- If Alex selects a function and asks **"explain this"**, the request takes a **slower path to a larger model**.
- Alex is waiting for that answer, so **a second or two** is acceptable.
- **Training on Alex's company's private code** stays out of the picture unless the customer **explicitly contracts** for it.

---

## 3. What You Need to Design

### The task

- Design the **context funnel** and the **latency budget** first.
- **Don't** send the whole repository to a large model.
- **Don't** let a cached or retrieved snippet **cross an access boundary**.

### The slice this case covers

- One slice of a full coding product:
  - **Fast inline completion** from code the developer may read.
  - **Slower explain and test help** on a separate path.

### The original prompt and its enterprise variant

| Source prompt | What it asks for |
|---|---|
| **Original: GitHub Copilot-style assistant** | Real-time completion, code explanation, unit-test generation, bug fixing, refactoring and developer Q&A in the IDE. How context engineering, semantic retrieval, model routing, semantic caching and output validation keep suggestions **fast, accurate and safe**. |
| **Enterprise variant** | A large company wants an **internal** assistant grounded in its **private repositories**. Adds **incremental indexing, repository ACLs, licensing** and **proof of productivity** on the same fast completion path. |

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI engineering** interviews.
- Especially a round on a **low-latency AI product** or a **developer tool over private code**.

### What it assumes you know

- Retrieval: **embeddings** and **code indexing**
- Caching
- Serving a **large language model (LLM)** and latency budgets
- Basic cloud architecture

### By the end you should be able to

- Explain the system **end to end**, starting from its **dangerous constraint**.
- Answer follow-ups on:
  - Index design
  - Cache correctness
  - Routing
  - Validation
  - Latency arithmetic
  - Security
  - Evaluation and rollout

### The framing to carry into the round

- A coding assistant is a **context-engineering problem before it is a model problem**.
- **"Must feel instant"** and **"must understand the whole repository"** pull in opposite directions.
- Most of the design is choosing **which few hundred tokens of code** earn a place in the prompt.
- Self-checks and the follow-up bank are in **the full casebook**.

---

## Quick Recall: Lines to Say in the Interview

- "Use a tiny permitted context, suggest fast, and validate or stay silent."
- "Under 300 milliseconds at p95, before the next keystroke."
- "A suggestion from a repository the developer can't clone is a leak, even when the code is correct."
- "Silence costs the developer nothing; a wrong or leaked suggestion costs trust."
- "The permission is checked again just before anything reaches the model."
- "Acceptance is logged; the source code isn't kept."
- "A coding assistant is a context-engineering problem before it is a model problem."
