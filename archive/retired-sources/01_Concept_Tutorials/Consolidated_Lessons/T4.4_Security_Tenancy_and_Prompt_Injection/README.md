# T16.6 Security, Tenancy and Prompt Injection: Consolidated Lessons

These eleven lessons are the site's teaching copy of module T16.6 "Security, tenancy and prompt injection". Each concept is taught once, in the house tutorial format, drawing only on the repository sources below. The site publishes them at `/learn/production-ai/security-tenancy-prompt-injection`.

| # | Lesson | Site slug |
|---|---|---|
| 1 | [Identity Verification with SSO and OIDC](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/identity-verification-with-sso-and-oidc.md) | `identity-verification-with-sso-and-oidc` |
| 2 | [Secrets and Per-Tenant Encryption Keys](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/secrets-and-per-tenant-encryption-keys.md) | `secrets-and-per-tenant-encryption-keys` |
| 3 | [Prompt Injection and Egress Control](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/prompt-injection-and-egress-control.md) | `prompt-injection-and-egress-control` |
| 4 | [Tenant Isolation Levels](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/tenant-isolation-levels.md) | `tenant-isolation-levels` |
| 5 | [Fair Sharing Between Tenants](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/fair-sharing-between-tenants.md) | `fair-sharing-between-tenants` |
| 6 | [Threat Model Each Request Path](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/threat-model-each-request-path.md) | `threat-model-each-request-path` |
| 7 | [Delegated Authority and Zero Ambient Authority](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/delegated-authority-and-zero-ambient-authority.md) | `delegated-authority-and-zero-ambient-authority` |
| 8 | [Tool Poisoning, Memory Poisoning and the Supply Chain](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/tool-poisoning-memory-poisoning-and-the-supply-chain.md) | `tool-poisoning-memory-poisoning-and-the-supply-chain` |
| 9 | [Policy Lives Outside the Prompt](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/policy-lives-outside-the-prompt.md) | `policy-lives-outside-the-prompt` |
| 10 | [Connecting a Customer's Account with OAuth](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/connecting-a-customers-account-with-oauth.md) | `connecting-a-customers-account-with-oauth` |
| 11 | [Practise Security and Tenancy Interview Questions](../../../../../learn/production-ai-engineering/production-ai/security-tenancy-prompt-injection/practise-security-and-tenancy.md) | `practise-security-and-tenancy` |

## Sources

- `01_Concept_Tutorials/FDE_Handbook/06_Cross_Cutting_Concerns/04_Prompt_Injection_Egress_Tenancy.md` (own material).
- `01_Concept_Tutorials/FDE_Handbook/06_Cross_Cutting_Concerns/01_Identity_Secrets_Tenant_Fairness.md` (own material).
- `01_Concept_Tutorials/Production_and_Platform_Judgment/01-identity-secrets-and-tenant-fairness.md` (own material; a near-duplicate of the Handbook document above).
- `01_Concept_Tutorials/Production_and_Platform_Judgment/Cross_Cutting_System_Design_Quick_Reference_v2.md`, §1 "Real Identity" and §6 "Fair Resource Sharing" (own material).
- Same-track context from `01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/05_The_Query_Graph.md` and `06_Output_Guardrails.md`, which the T16.5 lessons teach; these lessons link to them rather than re-teach them.

The source files stay in the repository unchanged. The site no longer publishes the first four as separate lessons; old URLs redirect to the matching lesson here.

The quick reference's other sections are taught elsewhere: §2 "Standard Tracing" and §7 "Failure Pattern Detection" belong to T16.9 Observability; §3 "Semantic Caching" and §9 "Build vs. Buy" to T16.10 Cost and latency; §4 "AgentOps on Databricks" and the rollout, A/B and rollback parts of §8 to T16.8 AgentOps; the evaluation parts of §8 are taught in T16.7 Evaluation and release gates; and §5 "Guarding Tool Calls" to T16.3 Robust agents.

Lessons 1 to 5 and the practise lesson draw only on the sources above. Lessons 6 to 10 (files `07` to `11`, added in November 2026; file `11`, on connecting a customer's account with OAuth, was added on 18 November 2026 for the Integration plan, with a fictional customer) are written for this site to close gaps found against an outside course outline. They cite public standards in their References and link to the earlier lessons rather than repeat them. Every claim, number and code idea in lessons 1 to 5 comes from the sources. Where two sources describe different mechanisms under the same name, the lesson says so: the enterprise RAG client's circuit breaker (3 consecutive outage exhaustions, 30 s) guards the model provider, while the quick reference's per-tenant breaker (50% errors, 60 s) guards other tenants. Each lesson ends with a Sources line naming the sections it used. Edit these files, not the generated copies under `site/content/learn/`, then run `npm run sync` from `site/`.
