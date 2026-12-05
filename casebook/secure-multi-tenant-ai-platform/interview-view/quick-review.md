# Secure Multi-Tenant AI Platform — Quick Review (Interview Format)

> **One sentence:** derive tenant context from verified identity once; enforce it independently everywhere; meter before LLM inference.

## 30-Second Cheat Sheet

- **The rule:** verify the tenant **once**, enforce it at **seven independent layers**, meter **before** the call.
- **Planes:** the control plane decides policy, region, tier, keys and budgets; the data plane enforces scope at every store and inference boundary.
- **Seven layers:** row, object, cache, queue, log, vector index, key.
- **Numbers (illustrative):** 500 tenants, 50k users, **200 QPS** peak, **20x** skew; 0.4 QPS mean per tenant hides concentration.
- **Fairness:** token bucket caps rate, **weighted fair queuing** decides order, reserved lanes protect contracts.
- **Failure defaults:** security defects fail closed, capacity degrades, metadata leaks quarantine.
- **Leak drill:** filter v3 dropped tenant equality and a connector flag skipped the ACL. An isolation failure, not a hallucination.
- **Release:** adversarial isolation suite; **zero** confirmed cross-tenant incidents; internal tenants first, dedicated tier last.

---

## 1. The rule and the request flow

### The rule

- **Derive tenant context from verified identity once; enforce it independently everywhere; meter before LLM inference.**
- **Control plane** decides tenant policy, region, tier, keys and budgets.
- **Data plane** enforces scope at every store and inference boundary.

### The flow

**verified IdP → tenant directory → immutable context → policy and allowed region → pre-call quota → tenant-scoped stores and retrieval → chunk-tenant post-check → LLM inference → typed output check → audit and usage**

- The platform hosts **assistants and bounded agents**. Their plans, prompts, tools, caches and traces **inherit tenant context**.
- **Model output can't establish identity or authority.**

### Ask first

1. **Data classes** in scope?
2. **Residency** for data, logs and backups?
3. **Shared versus dedicated** exceptions?
4. **Peak skew** and per-tenant SLO?
5. **Federated identity** and keys?
6. **Contractual budgets?**
7. **Verified export and deletion?**
8. **Audit evidence?**

---

## 2. Seven layers, numbers and the tier trade-off

### Seven layers

**Row · object · cache · queue · log · vector index · key**

| Layer | The rule to say |
|---|---|
| **Row** | The store refuses an unscoped read through RLS, with an app role that is **not owner, superuser or BYPASSRLS** |
| **Vector index** | Scoped at **ingest**, at **query** and at **final context assembly** |
| **Cache** | Key includes **tenant, permission signature and version** |
| **Key** | Per-tenant data keys under a KMS master key: storage access yields **ciphertext**; crypto-shredding needs **verified destruction of every decryption path** |

### Numbers (illustrative sizing)

| Item | Current | At 10x |
|---|---|---|
| Tenants | **500** | **5,000** |
| Active users | **50k** | |
| Peak | **200 QPS** | **2,000 QPS** |
| Skew | **20x** | |
| Strategy | pooled plus quotas | **partitioning** replaces pooled-plus-quotas |

- A mean of **0.4 QPS per tenant hides concentration.**
- **Cost:** `C_tenant = C_fixed/N + C_usage + C_isolation`.

### The tier trade-off

**shared enforced rows (default) → separate namespace → dedicated region, cluster and keys**
- Escalate when **risk, residency, SLO or contention** justifies it, **on measurable thresholds**.

### Rate, order, contracts

- **Rate limits** cap a tenant's own usage with a **token bucket**.
- **Weighted fair queuing** decides order under contention.
- **Reserved lanes** protect contracts.
- **Budgets are checked before the call.**

---

## 3. Failure defaults and the leak drill

### Failure defaults

| Trigger | Default |
|---|---|
| Missing predicate or mismatched retrieved chunk | **Fail closed**, audit, stop the path |
| Cross-tenant cache hit | **Security incident**; disable, purge, inspect the served window |
| Queue leaks metadata | **Quarantine**, investigate, rotate credentials if needed |
| One tenant over quota | **Degrade that tenant**; the fair queue protects others |
| Policy or key unavailable | **Block** the protected operation |
| Regional control outage | **Safe local-policy reads only**; queue or block sensitive changes |

- **The pattern:** security defects fail closed, capacity pressure degrades, metadata leaks quarantine.
- **The drill:** detect → refuse and log → contain → recover → prevent.

### The leak drill

- **What happened:** an Acme request cited a Globex document, because **filter v3 dropped tenant equality** and a **connector flag skipped the ACL**.
- **Respond:**
  1. Roll back v3.
  2. Purge caches.
  3. Block mismatched chunks.
  4. Search mismatch traces.
  5. Notify the customer.
- **Prevent:**
  - [ ] a **non-bypassable predicate**
  - [ ] a **post-retrieval check**
  - [ ] a **negative release gate**
- **It's an isolation failure, not a model hallucination.**

---

## 4. Release, rollout and the closing lines

### Release gate

- [ ] An **adversarial isolation suite** passes.
- [ ] **Any unexplained boundary failure blocks promotion.**
- [ ] Confirmed cross-tenant incident target: **zero**.
- **Track separately:** per-tenant p95, quota rejections, cost per tenant, isolation-test pass rate, regional failover time.

### Rollout

**internal tenants → adversarial suite → small shared tenants on conservative quotas → policy-justified dedicated tier**
- Each phase has **an owner, a go/no-go and rollback by tenant and region**.

### Lines that carry the round (from the source)

1. "Tenant context comes from verified identity, never the request body, is established once, and becomes immutable."
2. "The control plane decides; the data plane enforces."
3. "Seven layers enforce independently, so one missed check is not a breach."
4. "A missing tenant predicate fails closed. It never reads whatever matches."
5. "The store refuses to return a row unless the request is already tenant-scoped."
6. "Security defects fail closed; capacity pressure degrades; metadata leaks quarantine."
7. "Size for the load shape, not the average. 20x skew means a few tenants drive peak."
8. "Pay the isolation premium only where a requirement demands it."
9. "A cache hit across tenants is a security incident, not a performance bug."
10. "Blast radius is the design unit."

> **Closing line:** success is adoption, an improved workflow and an operations team that can support the platform, with tenant boundaries it can prove.

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Verify the tenant once, enforce it everywhere, meter before the call."
- "Row, object, cache, queue, log, vector index, key."
- "500 tenants, 200 QPS at peak, 20x skew: the 0.4 average hides the shape."
- "Token bucket for rate, weighted fair queuing for order, reserved lanes for contracts."
- "Fail closed on security, degrade on capacity, quarantine metadata leaks."
- "Filter v3 dropped tenant equality and a connector flag skipped the ACL: isolation failure, not hallucination."
- "One unexplained boundary failure blocks promotion."
- "Blast radius is the design unit."
