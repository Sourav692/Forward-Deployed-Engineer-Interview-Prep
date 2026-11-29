# Configurable Platform for Customer Workflows — Technical Deep Dives (Interview Format)

> **The goal:** back the design with concrete state: four records, four API contracts, a publish path that fails closed, named failure cases, and honest answers on cost, build or buy, regulation and AI.

## 30-Second Cheat Sheet

- **Four records, four owners:** `WorkflowTemplate` (product and platform), `TenantConfig` (customer values), `AdapterDefinition` (integrations), `ConfigDeployment` (ops).
- **What's live?** `ConfigDeployment`, the **append-only ledger**, not `TenantConfig`. A rollback is a **new event**.
- **Ledger and flags must not drift:** derive flag state from ledger events, or write the ledger first and replay the flag change until it succeeds.
- **Idempotent deploys:** same key + same body → same `dep-555`; same key + changed body → **422**; retry still in flight → **409**.
- **Publish order:** parse → validate → authorise-by-policy → persist. Cheap checks fail fast; **nothing is written** until all pass.
- **Caps are illustrative:** 50 fields, 10 approvals, 20 integrations, SLA 1–168 hours.
- **Six primitives:** timeouts, retries, idempotency, circuit breakers, dead-letter handling, human escalation.
- **Gaps the source closed:** a four-line cost model, build the engine and buy the commodity, residency and audit, and **no AI in the design** (say so plainly).

---

## 1. Four records and who owns them

- Interviewers trust **concrete state** more than abstractions.
- Say what is **durable** and what can change, what carries a **version**, what gets **deployed**, and what happens when an **identical request arrives twice**.

### WorkflowTemplate: the shared blueprint

- `WorkflowTemplate(id, engine_version, schema)`, owned by **product and platform**.
  - `id`: primary key.
  - `engine_version`: names the evaluator and renderer that can read this template.
  - `schema`: the permitted shape of fields, approvals and integrations.
- **Lifecycle:** `draft → published`. Once published, the artifact **never changes**; new behaviour needs a new template version.
- **Retention:**
  - Published templates are kept for the **product or contract window**, because older tenant configurations must still resolve against the precise template they were validated with.
  - Drafts can be **garbage-collected** after sitting idle for a safe period.

### TenantConfig: one customer's overlay

- `TenantConfig(tenant_id, template_id, version, values)`: the overlay one customer applies on a template.
  - Key in practice: `(tenant_id, version)`.
  - `values` carries **only the tenant parameters the template schema permits**.
- **Lifecycle:** `draft → validated → deployed` or `rolled_back`.
  - Failed validation → back to `draft/needs_fix`, **keeping its version number**.
- **Retention:** every published and rolled-back version is kept, so audit and rollback both work. Drafts follow platform policy and are dropped once abandoned or superseded.
- **Split:** what the values mean for the business is the **tenant's** decision; validating and storing them is the **platform's** job.

### AdapterDefinition: the contract with one downstream system

- `AdapterDefinition(name, contract_version, permissions)`: the contract for one downstream system (CRM, ticketing, storage, messaging).
  - Key: `name` + `contract_version`.
  - `permissions`: the scopes and capabilities the adapter needs, so the platform can **reject a configuration requesting an adapter it has no safe way to call**.
- Run by the **platform or integrations team**.
- Contracts ship as versions and **retire only when no active tenant configuration relies on them**.
- Retired definitions stay available for past deployments and debugging, **flagged inactive** so a new configuration can't select them.

### ConfigDeployment: the deployment ledger

- `ConfigDeployment(tenant_id, version, state)`: the **only** record that decides which of `draft`, `validated`, `deployed`, `rolled_back` or `failed` applies.
- Ops and support read it to see **which version is live right now**.
- **Drift risk:** the feature flag service also holds "what is live" state. Keep them aligned:
  - **Either** derive flag state from ledger events,
  - **or** write the ledger event first and replay the flag change from it **until it succeeds**.
  - Otherwise a rollback can be recorded **while the old flag still serves the bad version**.
- Each state change is **appended**; nothing is rewritten in place.
- A rollback adds a fresh deployment event pointing at an earlier good version.
- **Retention:** the whole history, for the full support and audit window (incident reviews, customer support and change tracking depend on it).

### The four records at a glance

| Record | Key | Owner | Lifecycle | Retention |
|---|---|---|---|---|
| **WorkflowTemplate** | `id` | Product and platform | draft → published; immutable once published | Published: product or contract window. Idle drafts: garbage-collected |
| **TenantConfig** | `(tenant_id, version)` | The customer (values); the platform validates and stores | draft → validated → deployed or rolled_back; failed validation returns to draft/needs_fix | All published and rolled-back versions |
| **AdapterDefinition** | `name` + `contract_version` | Integrations team | Versioned; retired when no active config uses it | Retired versions kept, flagged inactive |
| **ConfigDeployment** | `(tenant_id, version)` events | Ops | Append-only state transitions | Full support and audit window |

- **Separate owners stop the records tangling.** Blur those lines and per-customer forks return.

> **Spoken answer ("what tells you which version is live?"):** "`ConfigDeployment`, not `TenantConfig`. A tenant can have many configuration versions, validated and waiting; only the ledger records which one is deployed. Its transitions are append-only, so support sees what's running and how it got there, and a rollback is a new event, not an edit in place."

---

## 2. API contracts and idempotent deployment

### Four API contracts

- At interview scale, show **one bounded declarative contract** plus a **write path that stops unsafe input before the registry sees it**.
- That proves the platform accepts limited configuration, checks it and publishes it as an immutable version.

#### `POST /v1/configurations/validate`

- Takes a draft tenant configuration; returns validation errors plus a **normalised preview**. **Never publishes.**
- **Auth:** bearer token or session scoped to the caller's tenant; validation only for tenants the caller may administer.
- **Body:** `template_id`, `version`, `values`, optional `idempotency_key` (so validation traces can be replayed). No write effects, so retrying is safe anyway.
- **Responses:** `200 OK` good preview · `400 Bad Request` wrong structure · `403 Forbidden` tenant mismatch or missing rights · `422 Unprocessable Content` schema or policy rules fail.

#### `POST /v1/tenants/{id}/deployments`

- Starts a deployment, usually from a version that already passed validation. Returns the **deployment ID and state**.
- **Auth:** caller belongs to tenant `{id}` or holds a delegated ops role. **Deploying into another tenant is refused.**
- **Idempotency (required, because it creates something):**
  - Same key + identical body → **same result**.
  - Same key + different body → `422 Unprocessable Content` (as the IETF Idempotency-Key draft recommends).
  - Retry while the first request is still in progress → `409 Conflict`.
- **Errors:** `401 Unauthorized` absent or expired credentials · `403 Forbidden` missing tenant permission · `404 Not Found` version doesn't exist · `409 Conflict` stale optimistic-concurrency token or key still in flight · `422 Unprocessable Content` syntax passes but policy fails, or key reused with a different payload.

#### `POST /v1/adapters/{name}/test`

- Runs an adapter mapping against a **harmless test payload or a sandbox endpoint**.
- **Auth:** integration maintainers or tenant admins only.
- **Body:** adapter name, test payload, mapping, optional sandbox selector. An idempotency key is **accepted**, so a retry doesn't produce a second test run or a second audit entry.
- **Errors:** `404 Not Found` unknown adapter · `403 Forbidden` lacking permission · `422 Unprocessable Content` mapping can't be applied · `502 Bad Gateway` (or similar) sandbox dependency fails.

#### `POST /v1/deployments/{id}/rollback`

- Records a **new rollback state** for the tenant; the old deployment is untouched.
- **Auth:** tenant scope plus either raised ops rights or an explicit sign-off route.
- **Body:** the target deployment or earlier good version, plus an **idempotency key** (rollback writes state and may be retried). Success returns the new deployment record; the previous one is **never overwritten**.
- **Errors:** `404 Not Found` no such deployment · `409 Conflict` live state changed so much that rollback is unsafe · `422 Unprocessable Content` target version no longer fits the current template or adapter contract.

| Endpoint | Writes state? | Idempotency key | Distinctive errors |
|---|---|---|---|
| `POST /v1/configurations/validate` | No; never publishes | Optional, for replaying traces | 400 structure, 403 tenant, 422 schema or policy |
| `POST /v1/tenants/{id}/deployments` | Yes; creates a deployment | **Required** | 401, 403, 404 version, 409 stale token or in flight, 422 policy or changed payload |
| `POST /v1/adapters/{name}/test` | Audit entry only | Accepted | 404 adapter, 403, 422 mapping, 502 sandbox |
| `POST /v1/deployments/{id}/rollback` | Yes; appends a rollback state | **Required** | 404, 409 unsafe live state, 422 target no longer fits |

**Rules shared by all four:**

- Authentication and authorisation are **tenant-aware**; writes across tenants are refused.
- Create-style calls **demand an idempotency key**.
- Same key and body → same answer. Reused key with a new body → **rejected, never a quiet update**.

### Walk through an idempotent deployment

**The call:** an ops client sends `POST /v1/tenants/acme/deployments` with body `{configVersion: 17, templateId: "tpl-9"}` and key `deploy-2024-11-18-001`.

1. **First call.**
   - The server creates `dep-555` and replies `201 Created` with `deployment_id=dep-555` and `state=deployed`.
   - The write log stores the **key, the result and a fingerprint of the request body**.
   - Scoped to **tenant and caller**, so one tenant's key can never replay another tenant's deployment.
   - Keys are kept for a **published retention window**; after it, the same key starts a new request.
2. **Timeout, retry with the same key and body.**
   - **No `dep-556` may appear.** The reply is identical and still refers to `dep-555`.
3. **Retry with the same key but `configVersion: 18`.**
   - The payload no longer matches → `422 Unprocessable Content`.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant C as Ops client
  participant A as Deployments API
  participant R as Configuration registry
  C->>A: POST key deploy-2024-11-18-001, configVersion 17
  A->>R: create dep-555
  A-->>C: 201 Created, dep-555
  C->>A: retry, same key and body
  A-->>C: same dep-555, no duplicate
  C->>A: same key, configVersion 18
  A-->>C: 422 Unprocessable Content
```
<!-- DIAGRAM:deep-dives END -->

- **Step 2 protects against duplicate side effects.**
- **Step 3 protects against a client reusing a key for a different intent.** Without it, a retry with changed data could silently deploy the wrong version under an old key.

### What a production service adds

The whiteboard version omits four things on purpose:

| Addition | What it does |
|---|---|
| **Optimistic concurrency** | Each write states the template or config version it expects to replace, so two operators can't race and silently overwrite. Expected version in the body → `409 Conflict`; in an `If-Match` header → HTTP semantics call for `412 Precondition Failed`. |
| **Idempotency** | Retrying after a timeout never yields a second deployment or version |
| **Bounded, safe retries** | Retry only failure types safe to repeat. **Never replay a rejected validation or authorisation**; that rejection isn't transient. |
| **Observability** | Each validation, deployment, adapter test and rollback carries the **request ID, tenant ID, idempotency key and configuration version**, so support can rebuild what happened without combing application logs |

> **Optimistic concurrency** = each write names the version it expects; if someone else changed it first, the write is refused instead of overwriting.

---

## 3. The publish path in code

### The smallest safe publication path

- Publication carries **the most risk**: bad structure, broken mappings or faulty versioning here can take production down.
- The source's **TypeScript sketch** is small but contains every control point. It's an illustration; the page doesn't run it.

**The pieces and the control each teaches:**

| Piece | Control |
|---|---|
| `WorkflowConfig` | Limits the shape to a **declarative contract with a version** (`version: 1`; `fields` typed as `text`, `number` or `date`; `approvals` with `when`, `role`, `slaHours`; `integrations` with `adapter`, `mapping`) |
| `JsonValue`, `JsonLogic` | Approval conditions as **data**: no route for arbitrary code |
| `ValidationError` | A fixed vocabulary of error codes (`path`, `code`, `message`) |
| `validateWorkflowConfig` | Type checks at the boundary: malformed payloads stop **before any business logic** (`invalid_type`, `unsupported_version`, `required`) |
| `validatePolicy` | Keeps authorisation and workflow rules apart from structure; rejects an approval **without a role or a positive numeric SLA** (`invalid_approval`) and a **duplicate approval role** (`duplicate_role`) |
| `validateAdapterMappings` | Compares integrations with an **allowlist** instead of trusting the author (`unknown_adapter`); rejects empty mapping keys (`invalid_mapping`) |
| `Registry.putImmutable` | **Appends** each write as a new version; never edits or replaces an earlier one |
| `Registry.versions` | Reads versions back **without exposing the store for writing** |
| `publish` | Runs the checks in the one order that holds up; expected failures return structured errors, anything unexpected returns a generic `internal_error`, **never a partial write** |

- **The JavaScript trap:** the SLA test is `!(slaHours > 0)` with a type check, because `undefined <= 0` is **false** in JavaScript. A missing SLA would otherwise pass.

```ts
function publish(configId: string, raw: unknown, allowedAdapters: Set<string>, registry: Registry): PublishResult {
  try {
    const config = validateWorkflowConfig(raw);          // parse
    validatePolicy(config);                              // validate
    validateAdapterMappings(config, allowedAdapters);    // authorise-by-policy
    const result = registry.putImmutable(configId, config); // persist
    return { ok: true, configId, version: result.version };
  } catch (error) {
    if (error instanceof ConfigValidationError) return { ok: false, errors: error.errors };
    return { ok: false, errors: [{ path: "$", code: "internal_error", message: "Unexpected failure during publish" }] };
  }
}
```

**The order:** raw input → `validateWorkflowConfig` (parse) → `validatePolicy` (validate) → `validateAdapterMappings` (authorise) → `registry.putImmutable` (persist). Each stage has a failure exit returning `ok: false`; only the last returns `ok: true` with `configId` and `version`.

> **Spoken answer ("why that order?"):** "Cheap structural checks come first and fail fast, so the costlier policy and adapter checks only run on sound input. Nothing is written until every earlier step passes, so the path fails closed: an error leaves the registry exactly as it was."

- **The registry keeps every version.** Each publish appends to the configuration's version list; `snapshot` holds the config exactly as published, so any earlier version can be **read back or redeployed**.
- The in-memory list stands in for durable storage. A production registry stores each artifact under `(configId, version)`, usually with a **content digest** beside it.

### Pin the contract and inject a failure

- A strong answer brings **two tests**: one pins the contract, the other injects a failure.

| Test | Input | Expected |
|---|---|---|
| **Contract test** | `cfg-1`: one `requester` text field; **two approvals for `manager`**, each `slaHours: 24`; no integrations; allowlist `crm` | `result.ok` is false; `errors[0].code` is `duplicate_role` |
| **Failure-injection test** | `cfg-2`: one approval (`manager`, `slaHours: 24`); integration with adapter `unknown`, mapping `{ a: "b" }`; allowlist `crm` | `result.ok` is false **and** `registry.versions("cfg-2")` has length 0: **nothing was written** |

- The contract test shows the API rejecting a config that is **structurally sound but breaks policy**.
- The failure-injection test confirms publish **fails closed**.
- **A real service would add:** tests for duplicate idempotency keys, deployment rollback, and a **concurrency test** proving stale versions are refused.
- Teams hire FDEs who can go from a customer's workflow pain → **state model → API semantics → validation code** fit for production.

### An interview-sized production sketch with caps

- Deliberately narrow. It shows **one publish-path invariant**: a configuration naming an **unknown adapter is refused before it can go live**.

> **Caveat:** the source chose these caps as **stand-ins, not platform standards**.

```ts
const ALLOWED_FIELD_TYPES = new Set(["text", "number", "date", "boolean", "email"]);
const MAX_FIELDS = 50;
const MAX_APPROVALS = 10;
const MAX_INTEGRATIONS = 20;
// approval.slaHours, if present: an integer from 1 to 168 (one week)
```

**What it adds over the first sketch:**

- The **expressive-power caps** from step 3 of the walkthrough: field, approval and integration counts.
- An allowlist of **five field types**.
- **Duplicate field key** rejection.
- An SLA bounded to **1–168 hours**.
- Checks for `tenantId`, an integer `version` of at least 1, plain-object `when` conditions and `mapping`.

**What it does differently:**

- Returns a **single error string** rather than structured errors.
- **Only validates; doesn't persist.**

**Its tests:**

| Test | Fixture (`configWithAdapter`) | Expected |
|---|---|---|
| Rejects an unknown adapter | `tenant-acme`, version 1, `manager` approval with `slaHours: 24`, adapter `arbitrary-shell`; registry knows only `crm` | Throws `/unknown adapter/`: **fails closed long before runtime** |
| Accepts a known adapter | Same, with adapter `crm` | `result.ok` is true |

- **What a real companion repository would still need:** tested dependencies, fuller schema validation, structured logging and a link to a real persistence layer.
- The test makes the invariant plain **without claiming the code is finished**.

---

## 4. Failure cases, primitives and runbooks

### Four more named failure cases

- The loop drill (walkthrough step 5) is the headline. Four others need a named mitigation:

| Failure | What happens | Mitigation |
|---|---|---|
| **Adapter contract changes** | A downstream service renames a relied-on field or changes its response shape; **every tenant on that adapter breaks at once** | Version adapters, pin the schema each expects, add compatibility checks, and **quarantine any mismatch** rather than letting it pass as a quiet partial success |
| **A tenant upgrade breaks an old field mapping** | After upgrading from version 1 to version 2, earlier integrations may still rely on the replaced mapping | Versioned field maps and a validated migration. **Keep the old mapping running until every execution using it has drained.** |
| **An untested feature-flag combination** | Two toggles each safe alone create a bad path together | A matrix of **known-safe combinations** for high-risk flags; ban unsupported combinations in production. At launch, any unreviewed combination **fails closed**. |
| **Custom code escapes the sandbox** | Once customer logic runs anywhere, a breakout is a **high-severity event** | Arbitrary code **off by default**. A sandbox gets least privilege, resource caps, outbound network limits and its own approval gates. A breakout **shuts the extension path and starts incident response**. |

### Six operational primitives

- At each failure, the system picks **the least dangerous next state**.

| Primitive | Rule |
|---|---|
| **Timeouts** | Each adapter gets its own explicit timeout, so one hung dependency can't stall the whole workflow |
| **Retries** | Only transient and idempotent operations; cap the attempts and back off between them |
| **Idempotency** | Any write the outside world can see carries an idempotency key (or another dedupe method), so a retry never repeats a side effect |
| **Circuit breakers** | When a dependency is plainly unhealthy, open the breaker: shed traffic at once instead of letting doomed requests pile up |
| **Dead-letter handling** | Once safe retries are used up, repeat failures go to a **dead-letter queue or failure inbox** a person can inspect |
| **Human escalation** | When the action can't be undone, the configuration is unclear, or the evidence points to a **policy breach rather than a passing outage** |

### Write evidence and runbooks before launch

They must cover:

- [ ] Who may publish configuration
- [ ] How versions get approved
- [ ] How to switch off a bad workflow
- [ ] How to rotate adapters
- [ ] How to revoke secrets
- [ ] How to replay one tenant's incident **without exposing another tenant's data**

> **Soundbite:** "A team that can't write these answers down in calm conditions won't find them in the middle of an outage."

---

## 5. Cost, build or buy, regulation and AI authoring

### How the source graded itself

- The source reviewed its guide once against a **20-point checklist** for design case studies.
- **Sixteen met; four fell short** as deliberate scope choices: unit cost by driver, build or buy, regulation and governance, responsible AI.
- It counted **eight stakeholder groups** by including the four roles beneath the four groups.

| Phase | Item | Source verdict | Where it's covered |
|---|---|---|---|
| Problem framing and discovery | 1. Feature request turned into a business outcome | Met | Walkthrough step 1 |
| | 2. Who the stakeholders are | Met; eight groups and roles | Walkthrough step 1 |
| | 3. Questions whose answers reshape the design | Met; six-question tree | Walkthrough step 2 |
| | 4. Splitting and ranking requirements | Met | Walkthrough step 2 |
| | 5. What is out of scope | Met; five MVP non-goals | Walkthrough step 2 |
| Estimation and architecture | 6. Rough sizing and capacity arithmetic | Met; worked estimate, envelope, sensitivity table | Walkthrough step 3 |
| | 7. Cost per unit, split by driver | **Partly met**; no table separates cost drivers | Cost model below |
| | 8. Whole architecture and data flow | Met | Walkthrough step 4 |
| | 9. Records and API contracts | Met; four records, four contracts | Deep dives 1 and 2 |
| | 10. Build or buy, vendor or model | **Not met** | Build or buy below |
| Trade-offs, security and reliability | 11. Named trade-offs with fair verdicts | Met; four pairs | Walkthrough step 8 |
| | 12. Threats and controls | Met; four controls | Walkthrough step 5 |
| | 13. Failure drills | Met; loop drill, four more cases, six-row policy table | Walkthrough step 5, deep dive 4 |
| | 14. How the system is tested | Met; contract, failure-injection and invariant tests | Deep dive 3 |
| Delivery, governance and communication | 15. Layered metrics and observability | Met; six metrics in four layers | Walkthrough step 7 |
| | 16. Staged rollout, risk register, rollback gates | Met | Walkthrough steps 6 and 8 |
| | 17. Regulation and governance depth | **Not met**; no data residency or industry audit regimes | Regulation below |
| | 18. Responsible AI and non-obvious risks | **Not met**; no AI component | AI authoring below |
| | 19. How people adopt the change | Met | Walkthrough step 6 |
| | 20. Talk plan and self-scoring rubric | Met | Practice (full casebook) |

- The source's author added a perspective on each gap. **Use these if an interviewer presses on one.**

### A four-line cost model

- Built on the **four-step capacity envelope** (walkthrough step 3).

| Line | What it prices | Driver |
|---|---|---|
| 1 | Each **validated version** | CPU and network for schema, policy, dependency and dry-run checks |
| 2 | Each **deployment** | **Fan-out** to tenant instances and downstream sync jobs; raw edit volume barely matters |
| 3 | Each **second a plugin runs** in the sandbox | Plugin run time |
| 4 | **Storage** | The version graph and the append-only `ConfigDeployment` ledger |

> **Soundbite:** "Tenants, not the platform design, set validation cost."

- Deep branching forms or many-clause rules make validation dearer even when nothing on the platform changes.
- So the **expressive-power limits** (max fields, max rule clauses, bounded plugin windows) control **cost as much as safety**.
- **Report cost per tenant, line by line.** A noisy tenant then shows up clearly, and "config or adapter?" becomes a debate about real figures.

### Build the engine, buy the commodity

- **The obvious question:** the workflow and rules engine. Build the declarative engine, or buy a **BPM** or workflow-orchestration product (a commercial rules engine, workflow-as-a-service) and keep the same control-plane/data-plane split around it.

> **BPM** = business process management. **SSO** = single sign-on, one company login for every app. **IdP** = identity provider.

| Part | Verdict | Why |
|---|---|---|
| **Identity and SSO federation** | **Buy** | Solved and commoditised; the vendor owns its security record and competes on it. Fits if customer admins log in through an enterprise IdP. |
| **Workflow engine** | **Build** | The differentiator is the constrained, tenant-safe configuration model (validation, versioning, sandboxing). No vendor can take responsibility for it, and it's what the interviewer wants designed. |
| **Adapter SDK** | **In between** | Reuse or buy a connector framework for common systems (CRM, ticketing). **Keep the adapter contract and permission model in-house**: the step 5 security controls depend on that trust boundary. |

### Regulation, residency and audit

- **Already there:** control/data plane split, data partitioned by tenant ID, each adapter scoped to one tenant.
- **Data residency extends that:**
  - Customers under different jurisdictions may need **region-fixed storage** for the configuration registry and workflow audit store.
  - `TenantConfig` and `ConfigDeployment` each gain a **region field**.
  - The ledger can then show where each tenant's data was held and where its workflows ran.

| Regime | How the publish audit log fits |
|---|---|
| **SOC 2, change-management criterion CC8.1** | Answers most of what an auditor asks: who signed off, what was tested, what shipped |
| **SOX IT general controls** | Same evidence |
| **HIPAA** | Does **less**: its audit-control rule targets activity on **any system storing health data**, beyond configuration changes alone |

> **SOX** = the Sarbanes-Oxley Act, the US law on financial-reporting controls. **HIPAA** = the Health Insurance Portability and Accountability Act, the US law protecting health data.

- **The remaining gap is modest:** an explicit **retention period per regulation**, added to the retention rules on the four records.
- **Raise it before anyone asks.** Pick one regulation matching the customer's industry. Good example: **SOX-style segregation of duties** for approval workflows in financial services, satisfied by the existing approval roles and audit trail with **no new infrastructure**.

### Responsible AI, and AI-assisted authoring

- **Nothing in this design is AI.** Its "intelligence" is deterministic validation, policy checks and rule evaluation.
- Bolting on a responsible-AI story would sound hollow. **Tell the interviewer that directly.**
- **If a later release adds an AI authoring helper** (for example, drafting an approval graph from a plain-language description):
  - Whatever it proposes is **untrusted input**.
  - It passes the **same schema, policy and cycle-detection gates** as human-written config.
  - It **never gets a route around them**.

> **Spoken answer (the trade-off):** "AI-assisted authoring adds risk at the boundary this design already treats as hostile, the path from config editor to validator. It raises the volume of untrusted input reaching the validator; the trust model stays the same."

---

## 6. References

The source checked these on **27 September 2026**. Each supports a specific claim.

| Reference | Supports | Used in |
|---|---|---|
| [The Idempotency-Key HTTP Header Field (IETF draft -07)](https://www.ietf.org/archive/id/draft-ietf-httpapi-idempotency-key-header-07.html) | 422 for a reused key with a different body, 409 for a retry while the first request runs, replay returns the original result | Deployment contract |
| [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) | Meanings of 409 Conflict, 412 Precondition Failed for a failed `If-Match`, and the 422 Unprocessable Content name | Optimistic concurrency |
| [AICPA 2017 Trust Services Criteria (revised points of focus, 2022)](https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022) | SOC 2 change-management criterion CC8.1 | Regulation |
| [PCAOB AS 2201: An Audit of Internal Control Over Financial Reporting](https://pcaobus.org/oversight/standards/auditing-standards/details/AS2201) | SOX audits test IT controls, including program changes and segregation of duties | Regulation |
| [45 CFR 164.312(b), HIPAA audit controls](https://www.law.cornell.edu/cfr/text/45/164.312) | HIPAA's audit rule covers activity on systems holding health data | Regulation |

---

## Quick Recall: Lines to Say in the Interview

- "Product owns the template, the customer owns the values, integrations owns the adapter, ops owns the ledger."
- "The ledger says what's live, not the config record. Rollback is a new event."
- "Same key and body returns dep-555 again; same key with version 18 gets a 422."
- "Never replay a rejected validation or authorisation; that rejection isn't transient."
- "Parse, validate, authorise-by-policy, persist. Nothing is written until every check passes."
- "The failure test proves the registry is still empty after a rejected publish."
- "Tenants set validation cost, so expressive-power caps control cost as much as safety."
- "Build the engine, buy the commodity, keep the adapter contract in-house."
- "Nothing here is AI. If we add AI authoring, its output is untrusted input through the same gates."
