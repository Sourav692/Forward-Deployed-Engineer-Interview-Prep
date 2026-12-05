# Consumer-Scale Chat Service — Case Brief (Interview Format)

> **The case in one line:** a consumer chat assistant where the model is stateless and the product is not, so state, streaming and GPU cost are the design.

## 30-Second Cheat Sheet

- **The product:** a **consumer chat assistant** for web and mobile. Answers stream **token by token**, and a conversation reopens **days later** with its history intact.
- **The hard part:** the **model is stateless**, the **product is not**.
- **State and cost are one problem:** every token the service remembers and re-sends is **paid for again** on the next turn.
- **The core idea:** **store every turn**, send the model **only what this turn needs**, and **stream** the answer back.
- **The whiteboard path:** **admit → load state → infer and stream → moderate → persist**.
- **The prompt:** "Design ChatGPT" (OpenAI) or "Design the Claude chat service" (Anthropic). **One design answers both.**
- **Scope:** sessions, streaming, admission, moderation and cost. **Training a model is out of scope.**
- **Every scale figure is a whiteboard assumption**, not a measurement of any real service.

---

## 1. A conversation product around a stateless model

### The product

- Design a **consumer chat assistant** for **web and mobile**.
- Many people send many messages.
- They watch answers arrive **token by token**.
- They expect to **reopen a conversation days later** with its history intact.
- The **GPU bill** has to stay under control while all of that happens.

### Why it's hard

- A **large language model (LLM)** receives one prompt, returns one answer and **keeps nothing between calls**.
- The service around it must:
  - **Store every turn.**
  - **Scope** each turn to the right user.
  - **Rebuild a bounded prompt** for the next turn.
  - **Stop spending compute** when nobody is reading.
- Every token the service remembers and re-sends is **paid for again** on the next turn.
- So **state and cost are the same problem seen from two sides.**

### The terms that carry the case

| Term | Meaning |
|---|---|
| **Stateless model** | The LLM keeps nothing between calls; each call gets one prompt and returns one answer |
| **Turn** | One user message and the answer to it |
| **Bounded context** | The prompt the service rebuilds for this turn: only what this turn needs, never the raw full history |
| **Admission** | The check that decides whether a request may proceed at all, or is rate limited |
| **Fair queue** | The queue in front of the model pool that stops one group's burst from stalling everyone else |
| **Streaming** | Sending the answer back token by token as it is generated |
| **Persist** | Storing the turn (and any partial answer) durably so it survives |

### The core idea in one sentence

**Store every turn, send the model only what this turn needs, and stream the answer back.**

**Admitted?**
- **No** → rate limited.
- **Yes** → load conversation → bounded context → fair queue and model pool → stream and persist.

---

## 2. Follow Sam's message through one turn

**The user:** Sam, a **free-tier** user, presses send.

1. **Admission and quota checks run first.**
   - When capacity is tight, **paid users may be served ahead of Sam**.
2. **Load state.**
   - The service loads Sam's conversation, including any **deletion rules** that apply to it.
   - If the whole history won't fit in the prompt, it is **not pasted in raw**: the service sends a **summary and the recent turns** instead.
3. **Input moderation** checks the message **before any GPU time is spent**.
4. **Infer and stream.**
   - A **GPU pool** generates the answer and streams tokens back.
   - **Batching and fair queues** keep a burst from one group of users from stalling everyone else.
5. **Output moderation** checks the stream on its way to Sam's screen.
6. **Tools, if used** (files, search or code) run **sandboxed** and with a **cap on steps**.
7. **Persist.** The finished turn is stored.
8. **If inference fails partway:**
   - The service **fails over** to another pool or region.
   - It **keeps the saved partial answer**.
   - It **never pretends the turn did not happen**.

- **The path to draw on the whiteboard:** **admit → load state → infer and stream → moderate → persist.**

---

## 3. What you need to design

### The prompt

- It arrives as one line: **"Design ChatGPT."**
  - Candidates report it from **OpenAI** interviews.
- A variant: **"Design the Claude chat service"**, reported from **Anthropic** interviews.
- **Neither comes with a worked design or a workload.**
- The source builds **one design that answers both**.
  - The Claude wording uses the **same architecture**, with more interview time on **batching, GPU capacity, queues and failover**.

### Scope

- **In:** one slice of the product: **sessions, streaming, admission, moderation and cost**.
- **Out:** training a foundation model. The design **serves models that already exist**.
  - Leave "we'll train a new model" out **unless the interviewer asks**.

> **Caveat:** every scale figure is a **whiteboard assumption, not a measurement of any real service**. Treat each number as a **placeholder for measured throughput**.

### What it assumes you know

- **LLM serving basics:** tokens, batching and streaming.
- **Caching.**
- **Rate limiting.**
- **Basic cloud architecture.**

### Related designs the source draws on

| Design | What it supplies |
|---|---|
| **Enterprise Knowledge Assistant** | User-filtered retrieval |
| **Secure Multi-Tenant AI Platform** | Quotas, fair queues and regional control |
| **Observability and Production Diagnosis** | Stage timing and abandonment |

### By the end you should be able to

- Explain the system **end to end at interview depth**.
- Answer follow-ups on:
  - Sizing
  - Conversation state and context
  - Streaming and cancellation
  - Model routing
  - Quotas and fair queues
  - Moderation
  - Regions and release gates
- Self-checks, the follow-up bank and the cost pivot are in **the full casebook**.

---

## Quick Recall: Lines to Say in the Interview

- "The model is stateless and the product is not."
- "Store every turn, send the model only what this turn needs, and stream the answer back."
- "State and cost are the same problem: every remembered token is paid for again next turn."
- "Admit, load state, infer and stream, moderate, persist."
- "Moderation runs before any GPU time is spent."
- "If inference fails partway, fail over and keep the partial answer; never pretend the turn didn't happen."
- "We serve existing models; training is out of scope."
- "Every number I use is a whiteboard assumption, a placeholder for measured throughput."
