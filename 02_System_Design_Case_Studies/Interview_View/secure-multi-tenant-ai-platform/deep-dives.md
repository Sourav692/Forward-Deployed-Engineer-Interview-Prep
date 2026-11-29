# Secure Multi-Tenant AI Platform — Technical Deep Dives (Interview Format)

> **What this part covers:** the mechanisms behind the follow-up questions. Tenant context, row-level security, per-tenant keys, tenancy tiers, fair queuing, unit economics, offboarding, a real cross-tenant leak and the isolation test.

## 30-Second Cheat Sheet

- **Authenticate before you authorise:** signature, issuer, audience, expiry, then the tenant directory. Body `tenant_id` and client headers are **untrusted**.
- **Four records, four boundaries:** `Tenant`, `Membership`, `UsageLedger`, `AuditEvent`. Writes need an **idempotency key** and **optimistic concurrency**.
- **RLS works only if the app role can't bypass it:** non-owner, no superuser, no BYPASSRLS; FORCE for owners. The failure is **"no data", never "all data"**.
- **Envelope encryption:** per-tenant data keys wrapped by a KMS master key. Crypto-shredding needs **every** decryption path gone, backups included.
- **Tiers trade cost for separation;** escalate on documented thresholds. Regulated industry alone doesn't force dedicated.
- **Token bucket meters rate; weighted fair queuing schedules.** Acme's 4 requests wait ~10 s behind Globex's 400 in FCFS, ~0.2 s with fair queues.
- **Isolation pays only where required:** $420 a month shared versus about $9,000 extra for dedicated (illustrative).
- **The leak was an isolation failure, not a hallucination:** filter v3 dropped tenant equality and a connector flag skipped the ACL.

---

## 1. Tenant context, authority and the data model

### Authentication before authorisation

- Validate the token's **signature, issuer, audience and expiry** with the customer's IdP **before any permission logic**.
- The **tenant directory** then maps the verified principal to membership, allowed region and deployment posture.
- Customer-owned groups may sync through **SCIM**. A renamed group or drifting mapping can **silently change who holds which role**: alert on both.

### Establish once, make immutable, propagate

- **Just-in-time provisioning** grants the **minimum local role** for that tenant on first sign-in.
- **Untrusted:** a `tenant_id` in the request body, and any header the client sets rather than a trusted gateway.
- **Propagate** the context to services, database sessions, cache helpers, queue messages, vector filters, inference and audit.
- **"Immutable"** = no downstream component can replace the tenant on the request object. A service that needs a different tenant **must fail rather than rewrite it**.

### Four records, four ownership boundaries

| Record | Fields | Owns |
|---|---|---|
| `Tenant` | `id`, `region`, `tier`, `key_ref`, `retention_policy` | **Data ownership:** placement, key and retention policy |
| `Membership` | `user_id`, `tenant_id`, `role`, `status` | **Authority:** who may act for the tenant, and how |
| `UsageLedger` | `tenant_id`, `period`, `tokens`, `requests`, `cost` | **Commercial control:** metering and attribution |
| `AuditEvent` | `tenant_id`, `actor`, `action`, `resource`, `decision` | **Defensibility:** evidence that the control ran |

### Two protections at every write boundary

| Protection | What it does |
|---|---|
| **Idempotency key** | Identifies the intended operation, so a retried request returns the original result instead of writing twice |
| **Optimistic concurrency** | Attaches an expected version to a write, so a concurrent writer's change causes a conflict instead of being silently overwritten |

- **Model output never flows raw** into the system: it's parsed into a typed schema and policy-checked before persistence or any downstream action.

---

## 2. Row-level security and the tenant predicate

### Follow one query

1. The app opens a database session and **sets the verified tenant** on it (for example a session variable holding `acme`).
2. An **RLS policy** says rows are visible only when their `tenant_id` equals that session value.
3. A developer writes a new report query and **forgets** `WHERE tenant_id = …`.
4. The database applies the policy, so the query **still returns only Acme's rows**.
5. If **no tenant was set**, the policy must **fail closed**: no rows or an error.

- **The failure is "no data", never "all data".**

### Connection-pool rules

- **Scope the tenant setting to the current transaction** and clear it before a pooled connection is reused.
- **Test Acme followed by Globex** on the same connection.
- A session variable **isn't authenticated by itself**: untrusted SQL must not be allowed to replace it.

### The precondition the source states precisely (PostgreSQL)

| Role | Subject to RLS? |
|---|---|
| Superuser | **Never**: always bypasses |
| BYPASSRLS role | **Never**: always bypasses |
| Table owner | Normally bypasses; **FORCE ROW LEVEL SECURITY** can subject it to the policy |
| Separate non-owner app role without bypass privileges | **Yes** |

- An app that connects as the **table owner** (a common development default) has **silently switched the protection off**.
- Connect as a **separate non-owner role**; use FORCE for owner coverage where required.
- **Test row visibility and INSERT/UPDATE checks.** A read-only test doesn't prove writes can't cross tenants.

### Partitioning alone isn't isolation

- If **one database credential can read every partition**, a missing predicate still reads across them.
- Partitioning becomes an isolation layer **only when each tenant's partition sits behind its own credentials**.

### The same predicate at every other layer

- **Vector chunks** get tenant metadata at ingestion; every query compiles a tenant filter; a final check compares request tenant with each chunk's tenant **before prompt assembly**.
- **Cache keys** carry tenant, permission signature and source or policy version, so a permission or content change can't replay an old entry.
- **Queue and dead-letter envelopes** carry tenant context.
- **Logs** omit raw prompts and secrets.
- The **Enterprise Knowledge Assistant** case's pre-filter plus authoritative post-check is the retrieval form of this rule. Tenant isolation must also cover **every path that doesn't retrieve**.

---

## 3. Per-tenant keys and envelope encryption

### Two levels of key

> **KMS (key management service)** = the service that stores and rotates encryption keys, so the wrapping key stays inside it.

- Each tenant's data is encrypted with **that tenant's own data key**.
- The data key is stored only **wrapped** (encrypted) by a **master key held in the KMS**.
- A conventional application may **temporarily hold a plaintext data key** while encrypting or decrypting. Minimise that lifetime and remove it from memory after use.
- **To read Acme's data:** a service asks the KMS to unwrap Acme's data key for an authorised request, then decrypts.

### Three events traced through the design

| Event | Result |
|---|---|
| **Raw read access to the storage layer** | Ciphertext only: no data key is stored in plaintext |
| **Acme's data key leaks** | One tenant exposed, not the fleet |
| **Acme leaves** | Inventory plaintext and wrapped data-key copies, replicas, cached keys and exports **before** claiming cryptographic erasure |

- A **per-tenant wrapping key with controlled deletion** can make the remaining ciphertext unusable **once every recovery path is gone**.
- **Deleting only the active wrapped-key row doesn't erase** a backup that retains it under a usable shared master key.
- That distinction decides **whether crypto-shredding actually occurred**.

### Compare one platform-wide key

- A single leaked key **exposes every customer at once**.
- There's **no per-tenant way** to make one customer's data unreadable.
- The master key still protects everyone in the envelope design, which is why it **stays inside the KMS and never leaves it**.
- For a dedicated tenant, the per-tenant key can be a **customer-managed key**, one of the triggers in the tiers deep dive.

---

## 4. Tenancy tiers and the dedicated threshold

- The three tiers **trade cost for separation**. The boundary moves from a **database predicate**, to a **schema boundary** in one cluster, to a **separate deployment** with its own region and keys.

| Tier | Acme's request | Boundary | Cost |
|---|---|---|---|
| **Shared rows with database enforcement (default)** | Acme's rows sit in the same tables as Globex's, tagged with `tenant_id`; the session carries `acme`; RLS returns only Acme's rows | A predicate: strength depends on the database enforcing it and on the six other layers | Lowest; fastest to ship |
| **Separate schema or namespace per tenant** | Routed to the `acme` schema; database grants stop Acme's role reading Globex's tables | Stronger, no second deployment | More objects to migrate and monitor per tenant |
| **Dedicated cluster, region and keys** | The regional scheduler routes to Acme's own deployment, sharing no database, cache or inference pool with Globex | Strongest | Most expensive: the isolation term is largest here |

- **Schema caveat:** a schema name or `search_path` setting alone **doesn't revoke cross-schema privileges**.
- **Compute default (source's trade-off pairs):** namespace isolation with strong network policy, admission control, resource quotas and service identity.

### Escalate on documented thresholds, not size

- **Triggers:** residency rules, strict latency SLOs, contention the shared tier can't absorb, a customer policy that demands harder separation.
- **The source's fact-check limits the regulated-industry argument:**
  - US Department of Health and Human Services guidance says **HIPAA doesn't require single-tenant hosting**.
    > **HIPAA** = the Health Insurance Portability and Accountability Act, the US law protecting health data.
  - US banking regulators' third-party guidance is **risk-based**, not a single-tenant mandate.
- **So regulated industry alone doesn't force the dedicated tier.** A specific contract, risk assessment or residency rule does.

---

## 5. Admission, rate limits and weighted fair queuing

### Two mechanisms, two jobs

| Mechanism | Job | How |
|---|---|---|
| **Token bucket** | **Meters** one tenant's rate | Holds up to B tokens, refills at r tokens per second; each request spends tokens; empty → delayed or rejected. **B = burst**, **r = sustained rate** |
| **Weighted fair queuing** | **Schedules** | One queue per tenant; the shared pool takes from queues **in proportion to weights**, not arrival order |

- **RFC 2697** describes this kind of meter. The source's note: **a token bucket meters rate, it doesn't schedule fairly**.
- **Demers, Keshav and Shenker's 1989** analysis is the classic description of fair queuing sharing a saturated resource proportionally.

### The trace (illustrative, invented numbers)

- **Assume** equal-cost, non-blocking work units and a pool serving **40 requests per second**.
- **Globex** submits **400 requests** in one burst, all **within its contractual quota**. A moment later **Acme** submits **4**.

| Scheduler | Acme's wait | Globex's burst |
|---|---|---|
| **One FCFS queue** | Behind all 400: **about 10 seconds**, although Acme exceeded nothing | Completes |
| **Per-tenant queues, equal weights** | Scheduler alternates; Acme's 4 served within roughly the **first 8 slots**, **about 0.2 seconds** | Completes at nearly the same time; the pool stays fully used |

- **Rate limits alone couldn't do this**, unless set so low that Globex's legitimate burst was refused.
- **For LLM calls with unequal lengths:** fair scheduling must account for **estimated tokens or service work** as well as request count, and **bound non-preemptible long requests**.

> **FCFS** = first come, first served.

### Reserved lanes and budgets before inference

- **Reserved lanes:** a slice of capacity held for contractual tiers, so a premium tenant's latency target survives contention **without a dedicated cluster**.
- Enforce **token, concurrency, burst and monetary** budgets before inference.
- **Reserve, then reconcile:**
  1. **Atomically reserve an upper-bound charge** from input size, output cap and allowed branch fan-out.
  2. Reconcile actual usage.
  3. Release the unused reservation.
- **Concurrent calls must not each spend the same remaining balance.**
- **A post-call bill is not a budget gate.**
- **Attribute** tokens, storage, retrieval, egress and reserved capacity per tenant in the usage ledger.
- **Too tight** → artificial failures. **Too loose** → one tenant's burst shifts onto its neighbours.

### One high-usage tenant

- **Segment by** key, user, feature, time, prompt version, tokens per request, batch jobs and agent steps.
- **Decide:** healthy adoption, a loop, abuse or a missing quota.
  - Healthy adoption → **capacity planning**.
  - The others → **throttle or pause**, then add **contract-aligned budgets and alerts**.

---

## 6. Unit economics: when isolation pays

### Three terms, three levers

`C_tenant = C_fixed/N + C_usage + C_isolation`

| Term | What changes it |
|---|---|
| `C_fixed/N` | Adding tenants shrinks it |
| `C_usage` | Model routing, caching and quotas |
| `C_isolation` | Tier choice |

### Worked example (illustrative, invented figures)

| Item | Value |
|---|---|
| Shared platform cost | **$60,000** a month |
| N | **500** tenants |
| Fixed share per tenant | $60,000 ÷ 500 = **$120** |
| Typical tenant usage | **$300** |
| Typical shared tenant total | $120 + $300 = **$420** a month, no isolation premium |
| Dedicated cluster, own keys, regional duplication | Might add **$9,000** of isolation cost, about **twenty times** the shared tenant's total |
| Fixed share at 5,000 tenants | **$12**, which widens the gap further |

- **The lesson (the source's):** pooled economics win when most tenants can share safely. The isolation premium is paid **only where a requirement demands it**, then **priced into that tenant's contract**.
- Use the equation to justify the dedicated threshold **with numbers**, never "big customers get dedicated".

---

## 7. Region, outage and offboarding contracts

### Residency and retention

- **Define policy centrally; enforce it regionally** where feasible.
- A residency rule includes **data, prompts, outputs, traces, logs, backups and derived indexes** such as embeddings.
- **Retention** attaches to the tenant record or a versioned policy it references, not scattered service flags.
- Decide **RPO and RTO per region** before designing replication and failover routing.

### Regional controller outage

- **Safe reads** may keep serving from valid local policy and preloaded keys.
- **Sensitive changes fail closed.**
- Work queued during the outage is **reconciled after recovery** against the authoritative policy source.

### Export and deletion

- **Inventory every tenant-owned surface:** relational rows, objects, embeddings, caches, queues, logs, derived artifacts.
- A **verified deletion job** runs across that inventory, records completion and lists **retention exceptions named up front**.

### Backups need honesty

- Erasure follows **restore and retention semantics**. Never claim an immediate surgical delete the backup design can't provide.
- **UK ICO guidance (right to erasure):** backups may be put **"beyond use"** until overwritten on schedule.
- **GDPR Article 17** sets the erasure duty itself.
- **Per-tenant keys strengthen the answer:** verified destruction of every tenant decryption path can make remaining ciphertext unreadable **before backups age out**.
- **Record pending KMS deletion separately** from completed destruction, and **clear cached plaintext keys**.
- **Neither a scheduled deletion nor one deleted database row** proves immediate erasure.

---

## 8. Reading the cross-tenant retrieval leak

### The setup

- Acme uses an **enterprise support copilot** over customer contracts, escalation policies and entitlements.
- The vector database stores chunks from **several enterprise customers in one collection**. Each chunk carries:
  - `tenant_id`, `doc_tenant_id`, `visibility`, `source_connector`, `acl_hash`, `metadata_filter_version`
- **The intended invariant:** request `tenant_id` matches `doc_tenant_id` on every retrieved chunk, **and** the ACL service authorises each chunk before it reaches the prompt.

> **ACL (access-control list) service** = records who may read each resource.

### The incident

- **On 2026-07-08** an Acme support agent asked whether Acme customers could receive premium onboarding under the 2026 renewal terms.
- The assistant said **yes** and cited a **"Premium Success Addendum" that belonged to Globex**.

### The source's telemetry

```
2026-07-08T09:12:44.129Z level=warn service=rag-api env=prod region=eu-central-1
  trace_id=trc_7f91c2 request_id=req_acme_88421 query_id=q_20260708_091244_19
  user_id=u_acme_support_044 tenant_id=acme user_role=support_agent
  workflow=contract_entitlement_answer retriever_version=2026-07-07
  metadata_filter_version=v3 filter_expression="visibility in ['public','internal']"
  expected_filter_expression="tenant_id == 'acme' AND visibility in ['public','internal']"

2026-07-08T09:12:44.388Z level=info service=vector-retriever
  trace_id=trc_7f91c2 collection=enterprise_contract_chunks index=contracts_hnsw_v22
  retrieval_k=12 returned_k=12 top_score=0.81
  retrieved_chunk_ids=[chk_globex_9921,chk_acme_1710,chk_acme_1709,chk_globex_9922]
  retrieved_doc_ids=[doc_globex_renewal_2026,doc_acme_msa_2025]
  doc_tenant_ids=[globex,acme,acme,globex]

2026-07-08T09:12:44.421Z level=error service=acl-enforcer
  trace_id=trc_7f91c2 acl_check=skipped reason="pre_authorized_connector_flag=true"
  connector=sharepoint connector_scope=tenant_shared acl_cache_key=acl:v2:sharepoint:contracts
  request_tenant_id=acme doc_tenant_id=globex policy_decision=not_evaluated

2026-07-08T09:12:45.221Z level=error service=response-evaluator
  trace_id=trc_7f91c2 eval=tenant_isolation_violation severity=critical
  response_served=true citation_doc_id=doc_globex_renewal_2026 citation_chunk_id=chk_globex_9921
  tenant_id=acme doc_tenant_id=globex human_review=false
```

### Read the four lines as one trace (`trace_id=trc_7f91c2`)

| Line | Service | What it shows |
|---|---|---|
| 1 | `rag-api` | Request correctly stamped `tenant_id=acme`, but filter `v3` applied only `visibility in ['public','internal']`; the expected expression also had `tenant_id == 'acme'` |
| 2 | `vector-retriever` | The consequence: `doc_tenant_ids` include `globex` **twice** |
| 3 | `acl-enforcer` | Second layer fails: check skipped because `pre_authorized_connector_flag=true`, so `policy_decision=not_evaluated` |
| 4 | `response-evaluator` | Critical isolation violation flagged **only after** `response_served=true`, citation pointing at the Globex renewal document |

### The source's root cause

- A **retrieval deploy on 2026-07-07** introduced filter version v3 to support **global product documentation**.
- The filter builder treated connector-level **"pre-authorised"** documents as safe and **omitted the tenant equality predicate** for one SharePoint collection.
- The ACL service then **skipped chunk-level checks** because it trusted the connector-level scope.
- The rollout reached **15% of Acme traffic at 08:45** on 2026-07-08, so the **live filter version and canary cohort** are part of the diagnosis.
- **Two supposedly independent layers both trusted the same connector shortcut.** That's exactly what the seven-layer independence rule exists to prevent.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant U as Acme support agent
  participant R as rag-api (filter v3)
  participant V as Vector retriever
  participant A as ACL enforcer
  participant E as Response evaluator
  U->>R: entitlement question, tenant_id=acme
  R->>V: filter drops tenant_id == 'acme'
  V-->>R: chunks from globex and acme
  R->>A: check chunks
  A-->>R: skipped: pre_authorized_connector_flag=true
  R->>U: answer citing Globex addendum
  E-->>E: tenant_isolation_violation after response_served=true
```
<!-- DIAGRAM:deep-dives END -->

### A confidentiality incident, not a hallucination

- The model **accurately summarised text it should never have received**.
- **So enforcement belongs outside the LLM and outside prompt instructions.**
  - With weak filters, a malicious user could deliberately query for **rare phrases** that retrieve neighbouring tenants' documents. No prompt wording would stop that.
- **OWASP's guidance on vector and embedding weaknesses (LLM08:2025)** lists this cross-tenant leak from missing vector access controls.
- The response, containment and prevention are worked as a drill in Practice (in the full casebook).

---

## 9. The interview-sized isolation test

### What it proves

- **One invariant at the API level**, not only in the database: a secret created under one tenant is **invisible** to another, and the other tenant **doesn't even learn it exists**.
- **404, not 403, is the point:** "forbidden" would confirm the ID is real.

```python
import pytest

class TenantSession:
    def __init__(self, tenant_id, store, next_id):
        self._tenant_id = tenant_id
        self._store = store
        self._next_id = next_id

    async def create_secret(self, value):
        secret_id = str(self._next_id())
        self._store[(self._tenant_id, secret_id)] = value
        return type("Secret", (), {"id": secret_id})()

    async def get_secret(self, secret_id):
        if (self._tenant_id, secret_id) not in self._store:
            return type("Response", (), {"status_code": 404})()
        return type("Response", (), {"status_code": 200, "value": self._store[(self._tenant_id, secret_id)]})()

class FakeApi:
    def __init__(self):
        self._store = {}
        self._next_id_value = 1

    def _next_id(self):
        current = self._next_id_value
        self._next_id_value += 1
        return current

    def as_tenant(self, tenant_id):
        if not tenant_id:
            raise ValueError("tenant context required")
        return TenantSession(tenant_id, self._store, self._next_id)

@pytest.mark.asyncio
async def test_cross_tenant_ids_are_invisible():
    api = FakeApi()
    created = await api.as_tenant("alpha").create_secret("A")
    response = await api.as_tenant("beta").get_secret(created.id)
    assert response.status_code == 404
```

### Trace it

1. `as_tenant("alpha")` **refuses to build a session without a tenant**: it mirrors failing closed on missing context.
2. The store is keyed by the pair `(tenant_id, secret_id)`, so **the tenant is part of the address**, not a filter applied afterwards.
3. Alpha creates secret `1`.
4. Beta asks for secret `1`; the lookup key `("beta", "1")` doesn't exist, so beta gets **404**.

- **The IDs are sequential and shared**, which makes the test meaningful: beta can guess alpha's ID and still learns nothing.

### Say what it omits

- Authentication middleware, request signing, database transactions, observability hooks and retry wrappers are **deliberately left out**. Say so in the interview.
- It's **one row of the adversarial suite**. The full suite repeats the same shape for stale cache reads, replayed tokens, malformed filters, namespace collisions, missing predicates and cross-tenant vectors.
- **Owner:** security engineering.

---

## 10. References

### What the references qualify

- PostgreSQL RLS, transaction-local settings, AWS data keys and KMS deletion **support the specific claims beside them**.
- The casebook **doesn't assert anything newer** about the products named.

### Reference list

| Reference | What it supports |
|---|---|
| [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) | Trust only verified tokens, claims or sessions, never client-set fields |
| [New name for Azure Active Directory (Microsoft Learn)](https://learn.microsoft.com/en-us/entra/fundamentals/new-name) | Azure AD is now Microsoft Entra ID |
| [PostgreSQL docs: Row Security Policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) | Superusers and BYPASSRLS always bypass RLS; FORCE can subject the table owner to it |
| [PostgreSQL RLS](https://www.postgresql.org/docs/18/ddl-rowsecurity.html) and [transaction-local settings](https://www.postgresql.org/docs/18/sql-set.html) | The RLS and session-setting claims |
| [AWS data keys](https://docs.aws.amazon.com/kms/latest/developerguide/data-keys.html) and [KMS deletion](https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys.html) | Data-key and key-deletion claims |
| [HHS: Guidance on HIPAA and Cloud Computing](https://www.hhs.gov/hipaa/for-professionals/special-topics/health-information-technology/cloud-computing/index.html) | HIPAA doesn't require single-tenant hosting |
| [OCC Bulletin 2023-17: Interagency Guidance on Third-Party Relationships](https://www.occ.gov/news-issuances/bulletins/2023/bulletin-2023-17.html) | Bank rules are risk-based, not a single-tenant mandate |
| [AWS KMS cryptography essentials (envelope encryption)](https://docs.aws.amazon.com/kms/latest/developerguide/kms-cryptography.html) | What per-tenant data keys wrapped by a master key protect |
| [Demers, Keshav, Shenker 1989: Analysis and Simulation of a Fair Queueing Algorithm](https://dl.acm.org/doi/10.1145/75247.75248) | Fair queuing shares a saturated resource proportionally |
| [RFC 2697: A Single Rate Three Color Marker](https://www.rfc-editor.org/rfc/rfc2697) | A token bucket meters rate; it doesn't schedule fairly |
| [ICO: Right to erasure](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/individual-rights/right-to-erasure/) | Backups can be kept "beyond use" until overwritten on schedule |
| [GDPR Article 17: Right to erasure](https://gdpr-info.eu/art-17-gdpr/) | The erasure duty itself |
| [OWASP GenAI LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/) | Cross-tenant leaks from missing vector access controls |

---

## Quick Recall: Lines to Say in the Interview

- "Validate signature, issuer, audience and expiry before any permission logic runs."
- "A service that needs a different tenant must fail rather than rewrite it."
- "If the app connects as the table owner, RLS is silently off. Use a non-owner role and FORCE."
- "The failure is no data, never all data."
- "Deleting one wrapped-key row doesn't erase a backup that still holds it under a usable master key."
- "A token bucket meters rate; weighted fair queuing schedules. Acme waits 0.2 seconds, not 10."
- "Regulated industry alone doesn't force dedicated; a contract, risk assessment or residency rule does."
- "The leak was a confidentiality incident, not a hallucination: two layers trusted the same connector shortcut."
- "404, not 403, so the other tenant doesn't even learn the ID exists."
