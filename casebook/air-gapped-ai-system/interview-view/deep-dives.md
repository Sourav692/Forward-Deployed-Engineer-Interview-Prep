# Air-Gapped AI System — Technical Deep Dives (Interview Format)

> **What this part covers:** the release records and APIs, two verifier sketches and their limits, four deployment trade-offs, and how to close the cost, build-versus-buy and governance gaps live.

## 30-Second Cheat Sheet

- **Three records** make the system governable: **ReleaseManifest** (what may deploy), **ModelDeployment** (what's live), **OfflineAuditEvent** (who did what, append-only).
- **Four APIs:** analyze, models status, validate, promote. **Every write path is idempotent**, and promote uses **optimistic concurrency**.
- **Verifier sketch:** shape checks → signature → per-artifact hashes, with **separate exception classes** for separate operator responses.
- **Its limits matter:** HMAC scaffolding, no closure check, no path containment, parses before it authenticates.
- **Tamper test:** proves one invariant: a tampered bundle is **refused and the evidence is kept**.
- **Replay gap:** signed material without a version lets an **older, validly signed bundle** replay. Sign the version.
- **Trade-offs:** smallest model that clears the bar; containers or appliance by the customer's standard; **fewer, more trusted releases**; start central.
- **Governance:** discussion maps (NIST 800-53 CM, AU, SC families), **not compliance claims**.

---

## 1. Release records and API contracts

### Three records, each with a key, lifecycle, retention rule and owner

| Record | What it is | Primary key | Lifecycle | Retention |
|---|---|---|---|---|
| **`ReleaseManifest(version, artifact_hashes, signatures, dependencies)`** | The promise a bundle makes: **the contract you deploy against** | `version`: one stable name to cite, rebuild against and promote | Written on the connected side → signed → carried in → validated → staged → promoted or rejected | Keep the manifest, signature material and enough dependency detail to show later why it passed or failed. Audit needs and local policy set it; **no universal standard** |
| **`ModelDeployment(model_id, version, hardware, status)`** | Runtime truth: which model is live, and where | Preferred: a dedicated `deployment_id` with a unique constraint over (`model_id`, `version`, `hardware`). Without it, that composite is the natural key. **Pick one on purpose.** | `staged` → `validated` → `active` → `draining` → `retired` | Enough history to answer "which model served this document when we analysed it?" |
| **`OfflineAuditEvent(actor, action, artifact_hash, time)`** | Which actor took which action on which artifact, and when | Usually an event ID, with the four-field tuple as the business key | **Append-only**: nobody rewrites an audit row | The customer's audit policy. Purge too eagerly and trust goes; keep too much and you may break local retention rules |

- **Without a vendor console, the audit log is the only way to reconstruct an incident.**

### Ownership is split deliberately

| Owner | Holds |
|---|---|
| **Build team** | Signed release material, until the handoff into offline validation |
| **Offline runtime** | Deployment state |
| **Security and operations** | The audit trail |

- The split stops a government network from becoming **one large mutable blob**.

### Four API contracts

| Endpoint | Plane | Takes → returns | Idempotency / guards | Errors it separates |
|---|---|---|---|---|
| **`POST /v1/documents/analyze`** | Data plane (analysts) | Authenticated document payload + optional idempotency key or analysis profile → typed result, request ID, pointer to model version | Same key + identical body → same result or a stable "already processed". **Same key + different body → reject as a conflict**: the key no longer names one operation | Bad input, unauthorised, no free model capacity, policy rejection |
| **`GET /v1/models/status`** | Operators' read path | → each model's deployment state, live version, readiness per hardware target | Repeated calls change nothing, **but callers still authenticate**: status can reveal operational details | Unknown model, not deployed, temporarily unavailable |
| **`POST /v1/admin/releases/validate`** | Control-plane gate | Bundle pointer or uploaded bundle → structured pass/fail or validation report | Idempotent per release ID: two runs on one bundle → **one logical validation record** unless content changed | Checks manifest signature, artifact hashes, every declared dependency present |
| **`POST /v1/admin/releases/{id}/promote`** | Control plane | Moves a release from `validated` to `active` | Three guards: **authorisation, policy checks, optimistic concurrency** | Refuses: can't promote from current state; target deployment changed since last read; live release isn't the one the client expected |

- **Authentication stays inside the boundary:** the offline identity provider or a token minted on the network itself. **"Just use OAuth" isn't an answer.**

### Optimistic concurrency and retries

1. Each release object holds a **revision token**.
2. The promote call sends it back.
3. If another operator already moved the deployment, the server **refuses the write**.
4. So two people can't push incompatible releases live at once.

- **Retry automatically:** safe reads and validation calls, **nothing else by default**.
- **Retry a promotion** only when it was built to be idempotent and a write token guards it.

### Version everything, not only public APIs

- Request and response shapes carry versions, so a manifest or validation-output change can't break older tooling overnight.
- Versioning covers the **bundle format, the manifest schema and the audit event schema** too.
- When nobody can update the offline environment at will, **every breaking change is a planned migration**, never a light refactor.

> **Spoken answer (source's 90-second implementation summary):** "I'd ship each release as a signed manifest that lists every artifact hash and declares every dependency. Deployment state lives apart from audit state. Versioned endpoints cover analysis, status, validation and promotion. Every write path is idempotent and uses optimistic concurrency. Release verification is the riskiest part, so I'd build and test it first: typed checks on the manifest, a signature check, a hash check per artifact, and clearly structured failure modes."

---

## 2. Read the verifier sketch piece by piece

### The order of checks

**read `manifest.json` + `manifest.sig` → valid JSON object? → `version`, `artifacts`, `dependencies` present? → verify signature over `canonical_json(manifest)` → hash each artifact vs manifest `sha256` → normalise dependencies → return `VerifiedManifest`**

| Check fails | Raises |
|---|---|
| Not valid JSON, or root isn't an object | `ManifestError` |
| Required field missing or wrong type | `ManifestError` |
| Signature invalid | `SignatureError` |
| `sha256` isn't a 64-char hex digest | `ManifestError` |
| An artifact's hash differs | `IntegrityError(path)` |
| A dependency isn't a non-empty string | `ManifestError` |

### The core lines (from the source sketch)

```python
def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")

def verify_signature(trusted_public_key, payload, signature):
    # Interview sketch: replace with a real signature primitive such as Ed25519 verification.
    expected = hmac.new(trusted_public_key, payload, hashlib.sha256).digest()
    if not hmac.compare_digest(expected, signature):
        raise SignatureError("manifest signature verification failed")

# inside verify_bundle, per artifact:
if len(expected_hash) != 64 or any(c not in "0123456789abcdef" for c in expected_hash.lower()):
    raise ManifestError(f"artifacts[{idx}].sha256 is not a valid hex digest")
actual_hash = sha256_hex(bundle.read_bytes(path))
if not hmac.compare_digest(actual_hash, expected_hash):
    raise IntegrityError(path)
```

- The full sketch (imports, `_require_str`, `_require_list`, normalisation) is in the full casebook.

### Piece by piece

| Piece | What it does | Why |
|---|---|---|
| **`canonical_json`** | Deterministic bytes: sorted keys, no extra whitespace | One logical manifest → same bytes → same signature |
| **`sha256_hex`** | Stable digest per artifact | Something fixed to compare against |
| **`verify_signature`** | **Labelled a sketch on purpose.** Uses HMAC even though the parameter is named `trusted_public_key` | Production needs a genuine **asymmetric** primitive such as Ed25519, where the enclave holds only a public key that **can't create** signatures, plus an approved key lifecycle |
| **Three exception classes** | `SignatureError` (who produced it), `ManifestError` (shape), `IntegrityError` (content) | **Each calls for a different operator response.** A fourth, `ValidationError`, is declared but never raised |
| **`VerifiedManifest`** | Frozen dataclass | Nothing quietly alters a successful result. **Limit:** the tuple holds dicts, which are still mutable; deep immutability needs more normalisation |
| **`_require_str`, `_require_list`** | Type checks at the boundary | Malformed input fails early, before any state moves |
| **`verify_bundle`** | Reads, parses defensively, checks fields, verifies signature over the canonical form, compares hashes with `hmac.compare_digest` | Constant-time comparison avoids leaking information through timing; returns a typed result the promote step can rely on |

> **HMAC** = hash-based message authentication code: a symmetric scheme where **the same secret both creates and checks** the tag.

### What the snippet leaves out on purpose

- **Concurrency and retries** belong in the production layer (covered in the records section above).
- **Observability:** surround the path with logs, counters and structured audit events. Each validation records **who validated which bundle, which hash it checked and, on failure, why**.

### Limits the source doesn't spell out (they matter for "complete")

1. **No closure check.** It validates dependency names but doesn't check the files exist or resolve transitive closure. **Prove closure separately.**
2. **No path containment.** It reads artifact paths from the manifest without rejecting absolute paths, `..` traversal or unsafe archive members.
3. **Parses before it authenticates**, then checks the signature over a **re-serialised copy**, not the exact signed bytes.
   - **Fix:** verify the signature over the raw `manifest.json` bytes first; parse only after it passes.
   - Re-serialisation works only if signer and verifier emit identical JSON (number formatting, escaping, key order): the problem **RFC 8785** canonicalisation addresses.
   - Python's `json.loads` silently **keeps the last of any duplicate keys** (see RFC 8259), so two parsers can disagree about what one manifest says.
4. **Case bug in the digest check.** It accepts upper-case hex but compares case-sensitively against lower-case `hexdigest()`, so a valid upper-case digest raises `IntegrityError`. **Normalise case before comparing.**
5. **A production verifier also:** bounds sizes, parses without executing, applies signer policy and target compatibility checks, writes durable local audit records, handles trusted timestamps and revocation.

### Contract and failure-injection tests

- **Goal:** show how the gate behaves on a pass and on a failure. Full coverage isn't the goal.

| Test | Setup | Expects |
|---|---|---|
| **1. Contract test** | Manifest `version` `"2024.10.1"`, artifact `model.bin` with its real hash, dependency `tokenizer.json`, valid HMAC signature | A normalised `VerifiedManifest` with the expected version, path and dependency tuple |
| **2. Failure-injection test** | Same, but `sha256` is `"0" * 64` and `model.bin` holds `b"tampered-weights"` | `IntegrityError` naming exactly `model.bin` |
| **3. (Source says a real repo adds)** | Damage `manifest.sig` | `SignatureError`, because a bad signature and a bad artifact need **different operational responses** |

- **Beyond that:** negative tests for malformed fields, missing files, unsafe paths, signer mismatch and incomplete closure.
- **For a whiteboard sketch:** one contract test and one failure-injection test are enough.

---

## 3. Prove one security invariant with a tamper test

### The point

- Interview code should **prove a security invariant**, not walk a toy happy path.
- **The invariant:** a tampered bundle is **refused before it's deployed**.
- It's a **separate, self-contained** example with its own `IntegrityError` and `verify_bundle`. **Don't concatenate it with the first sketch.**

### How it differs from the first sketch

| Difference | Detail |
|---|---|
| **`signer` field** | Must match the pinned local key **before anything else happens** |
| **Artifacts as a path-to-hash map** | On disk, hashed in **1 MB chunks** (`1024 * 1024`) so large model files don't load into memory |
| **Missing artifact** | Detected explicitly: `missing artifact: <path>` |
| **Audit on every outcome** | Every refusal appends an `AuditEvent` with the reason; acceptance is audited too |

### Check order in `verify_bundle`

1. Load the manifest: missing → `"missing manifest"`; bad JSON or not an object → `"invalid manifest"`.
2. `signer` ≠ trusted key name → audit + `"untrusted signer"`.
3. `signature` missing or empty → audit + `"missing signature"`.
4. `artifacts` not a dict → audit + `"invalid artifact list"`.
5. For each artifact: bad entry types → `"invalid artifact entry"`; file absent → `"missing artifact"`; hash differs → `"hash mismatch: <path>"`.
6. HMAC over `{"signer", "artifacts"}` (sorted, compact JSON) ≠ `signature` → `"signature verification failed"`.
7. All pass → audit `"bundle accepted"`.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant T as Test
  participant B as Bundle on disk
  participant V as verify_bundle
  participant A as Audit log
  T->>B: write bundle signed by offline-root-1
  T->>B: replace model.bin with "tampered"
  T->>V: verify_bundle(bundle, trusted_key, audit_log)
  V->>V: signer ok, signature present
  V->>B: hash model.bin in 1 MB chunks
  V->>A: append "hash mismatch: model.bin"
  V-->>T: raise IntegrityError
  T->>B: assert tampered file still on disk
```
<!-- DIAGRAM:deep-dives END -->

### Trace the test

1. Write a bundle signed by **`offline-root-1`** (secret `b"local-trust-root-secret"`, model bytes `b"approved-model-bytes"`).
2. Overwrite `model.bin` with `b"tampered"`.
3. Verification passes the **signer** and **signature-presence** checks and reaches the hash loop.
4. It appends an audit event and raises **`IntegrityError("hash mismatch: model.bin")`**.
5. The test asserts **an audit event exists** and **the tampered file is still on disk**: the evidence was preserved, not overwritten.

### From interview sketch to production

- **Keep the control flow**; replace the teaching scaffold with a hardened verifier:
  - check the manifest schema explicitly;
  - write structured audit events to local storage;
  - add negative tests for signer mismatch, a malformed manifest, a missing file and a broken dependency closure.
- **Further limits worth naming:**
  - The HMAC secret is **symmetric scaffolding**, like the first sketch.
  - The in-memory audit list **isn't durable**.
  - The hash loop checks only the listed artifacts, so **transitive closure still needs its own preflight**.
  - Bundle-relative paths need **containment checks**.

### Two ordering points

1. **It hashes files named by a manifest it hasn't authenticated yet**, so an attacker-controlled manifest can direct file reads. **Check the signature first.**
2. **The signed material covers only `signer` and the artifact map: no version, no expiry.** An older, validly signed bundle **replays cleanly**.
   - The Update Framework calls this a **rollback attack**.
   - **Fix:** sign the version and refuse any bundle older than the installed release unless a **recorded rollback decision** allows it.

### What it proves and what it doesn't

- **Proves:** the system won't install a bundle whose integrity it can't establish.
- **Doesn't certify:** key protection, safe extraction, atomic installation or regulatory compliance.

---

## 4. Four deployment trade-offs

### One pattern for every trade-off

1. Lay out **both options**.
2. Name the **deciding factor** in terms of the customer's real constraints.
3. **Commit to a default** and say when you'd leave it.

- Use the same pattern live for trade-offs not listed here.

| Trade-off | Option A | Option B | Deciding factor | Default |
|---|---|---|---|---|
| **Model size vs hardware fit** | Bigger: may improve extraction and summaries, but may not fit GPU memory, answers slower, harder to patch, may need new hardware | Smaller: fits, simpler to support, may struggle with noisy documents, specialised vocabulary or long context | Task type. Triage or structured extraction → a reliable small model can beat a brittle large one. Subtle legal or technical interpretation can justify bigger hardware, **only if operators can sustain and safely patch it** | **Smallest model that clears the quality bar on the customer's own documents.** "Always biggest" and "always smallest" are both wrong |
| **Containers vs virtual appliances** | Containers: portable, repeatable, cleaner separation; fit an existing platform team refreshing components one at a time | Appliance: whole stack sealed in a fixed boundary, fewer moving parts, easier for some security teams to review | **Operational complexity vs governance simplicity**; the organisation's existing standards | A hardened virtualisation standard → appliance. An existing secure container platform → containers |
| **Update frequency vs accreditation cost** | Frequent: less vulnerability exposure, better quality, faster feedback | Each update packaged, signed, transferred, verified, staged, tested, approved, and may trigger re-accreditation | The **governance load** the customer can carry. "Ship weekly because we're agile" is wrong | **Fewer, more trusted releases.** Security patches on a **separate track** (still with provenance and validation, a pre-agreed faster approval path); prebuild trusted bundles; dev → staging → enclave; make each high-friction change smaller and more predictable |
| **Central cluster vs workstations** | Central: easier to manage and observe, every analyst gets the same models; one asset to protect and monitor closely | Workstations: suit a heavily segmented network, low volume, or limited central infrastructure; harder patching, more support, weaker consistency | User count, concurrency, isolation needs, how much central admin the customer can sustain | **Start central** if the enclave can host it; fall back to workstations for isolated teams or cut-off sub-enclaves |

> **Soundbite (source's model-size line):** "I'd pick the smallest model that clears the quality bar on the customer's own documents. Each step up in size competes for enclave hardware, adds latency and adds accreditation work."

- **Source phrasing on update frequency:** "I'd favour fewer releases that we trust more. In an air-gapped setting, change costs you in engineering and in governance."

---

## 5. Cost, build-versus-buy and governance gaps

### The source scored itself and published the result

| Rubric result | Detail |
|---|---|
| **Scale** | A 20-item rubric in four phases |
| **Covered** | **17** items |
| **Item 7: unit economics and cost drivers** | **Absent.** The Cost SLI and rollout discussion stay qualitative; no figures were invented |
| **Item 10: build vs buy, vendors, model choice** | **Partial.** Weighs model size but assumes every component is built in-house |
| **Item 17: regulation and governance depth** | **Absent.** Accreditation, approval gates and audit trails run through the design, but **no framework is named, deliberately** |
| **Item 18: responsible AI** | **Covered** through correctness, governance and integrity (audit evidence, signed provenance, fail-closed policy), not bias or fairness |

- **No second review was run.** The source author then sketched how to close each gap live, using only the existing architecture.

### Unit economics without invented numbers

- **Shape from the replica formula:**

`cost per document = (GPU-hours on the model server + amortised storage and index + telemetry and audit storage) / documents handled in that window`

- Support and update effort belong in the overhead too.
- **A fixed pool simplifies this:** replicas can't grow, so the question becomes how much of the pool this workload uses. The **477-replica** example already says: far more than exists.
- Present it as **cost per analyst-hour saved against GPU-hours burned**; use the baseline-versus-10x table for the scaling argument, not a dollar figure you can't defend.
- Without the customer's GPU procurement cost and fully loaded analyst cost, sketch only the shape and **invite the interviewer to supply one real figure** as an anchor.
- **Never make up a cost-per-document number.**

### Build or buy, per component (the nine components make it a per-component call)

| Bucket | Components | Why |
|---|---|---|
| **Buy or adopt** (if on the approved products list) | Offline registry and package mirror, identity-provider integration, telemetry stack | Commodity infrastructure. A bespoke air-gapped mirror could take **months** to re-solve a problem the accreditation programme may already have cleared a vendor for |
| **Build** | Document pipeline's redaction and extraction logic, release manifest schema, the `verify_bundle` integrity gate | **No vendor can own** domain-specific redaction correctness or a manifest schema shaped around this customer's audit policy |
| **Caveat** | A vendor platform could still supply some verified mechanisms | If the customer accepts its evidence and support model |

- **Source's rule of thumb:** buy solved, security-commoditised problems whose vendors already hold the right government credentials (identity brokers, package mirrors, base OS images); **build only the boundary logic and the mission pipeline**.

### Governance frameworks as conditional context

- **US government on-premises procurement signals** (source):
  - a product on **NIAP's Product Compliant List** under Common Criteria;
  - a published **DISA STIG** (Security Technical Implementation Guide) for it.
- **FedRAMP is the wrong yardstick here:** it authorises **cloud services**, not on-premises products.
- **If the enclave is US government**, the source would name **NIST SP 800-53 Rev 5** and map control families onto controls the design already has:

| Control | What it is | Maps to |
|---|---|---|
| **CM-3** | Configuration change control | Signed release manifest |
| **CM-14** | Signed components | Signed release manifest |
| **AU-2** | Event logging (Rev 5 retitled it from "Audit Events") | Offline audit log |
| **AU-12** | Audit record generation | Offline audit log |
| **SC-7** | Boundary protection | Fail-closed dependency policy |

- **Export-controlled technical data:** ITAR/EAR rules could limit which analysts may see some documents at all; the compliance officer adds that as a **new constraint in the stakeholder map**.

> **Spoken answer (source's version):** "I don't know yet which framework governs this enclave. But what I've already described (append-only audit, signed provenance, fail-closed promotion) maps cleanly onto the CM and AU families in NIST 800-53. So once we learn the exact framework, the architecture stays put. Only the format of the evidence changes."

- **These are discussion maps, not compliance claims.** The customer's compliance authority decides which framework applies, which controls are in scope and what evidence counts. **No architecture sketch establishes legal compliance or an authorisation to operate.**

---

## 6. Source references

- **Primary references:** NIST SP 800-53 Rev 5; RFC 8785 JSON canonicalisation; RFC 8259 on duplicate object names; The Update Framework specification; DistServe on prefill and decode (arXiv 2401.09670); the SLSA specification.
- The source author **checked these on 27 September 2026**. They support the standards and supply-chain claims; **verify current requirements with the customer's authorised reviewers**.

| Reference | What it supports |
|---|---|
| NIST SP 800-53 Rev 5 control catalog (OSCAL JSON) | Control titles for CM-3, CM-14, AU-2, AU-12 and SC-7 |
| FedRAMP | Authorises cloud services, not on-premises products |
| NIAP Product Compliant List | Common Criteria listing for commercial IT products in national security systems |
| DISA Security Technical Implementation Guides | DoD configuration guides for operating systems and other products |
| SLSA provenance specification v1.0 | Build provenance attestations. The SLSA site now marks later versions current (**v1.2 in November 2026**), so check the version the customer's policy names |
| Python `hmac.compare_digest` | Constant-time comparison to reduce timing attacks |

- The full casebook has the links.

---

## Quick Recall: Lines to Say in the Interview

- "The manifest is the contract I deploy against; the audit log is append-only and is my only incident record."
- "Same idempotency key with a different body is a conflict, not a replay."
- "Promote carries a revision token, so two operators can't push incompatible releases at once."
- "Three exception classes, because a bad signature and a bad artifact need different responses."
- "The sketch uses HMAC as scaffolding; production needs Ed25519-style asymmetric signatures."
- "Verify the signature over the raw bytes first, then parse."
- "Sign the version too, or an older signed bundle replays cleanly."
- "Smallest model that clears the bar on the customer's own documents."
- "These are discussion maps onto NIST 800-53, not compliance claims."
