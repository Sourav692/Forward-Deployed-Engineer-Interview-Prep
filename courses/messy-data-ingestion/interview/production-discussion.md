# Messy Data Ingestion: what changes in production?

Use the final session's theory and interview allocation for this discussion. The same questions can be revisited during the final ten minutes of the mock. The controls below are proposals to defend, not deployments completed by the course.

The pipeline preserves ACL metadata for downstream use. A production retrieval service must authorise each caller and filter by scope. An export containing ACL fields does not enforce access by itself. Define deletion and replacement of obsolete restricted chunks before exposing search.

For delivery, version the source contract, normalisation rules, pipeline, and chunking policy. Retain immutable source exports and their manifests. Before/after hashes detect observed changes but do not isolate a concurrently changing source transactionally.

Monitor disjoint record outcomes, quarantine reasons, failed files, reconciliation, publication status, and retained source locations. Report an unreadable remainder without inventing its size. Define who reviews mapping changes and how rejected records are replayed.

The local publication design assumes a single writer and process interruption. Durable storage, power-loss recovery, concurrent writers, and external index updates need separate designs and fault tests. Iterator readers avoid materialising reader output, while identity state can still grow and pairwise similarity review can grow quadratically. Propose disk-backed state after measuring the actual workload.

## Defend two decisions

1. An ACL changes after chunks were indexed. Which old entries must be removed or made inaccessible?

2. The export ends early. Can absent documents be deleted from the index?

3. A second writer starts while CURRENT is being replaced. Which local assumption has changed?

Use one observation from your own run for each answer. Name the proposed change, an alternative, its cost or failure mode, and a verification step. Keep a diagram and [decision record](decision-record-template.md). The reviewer uses [the separate key](mock/reviewer-key.md).

The course [reference list](../REFERENCES.md) records tested runtime limits. Primary references checked for this assessment on 8 December 2026: [Python 3.12 atomic replacement](https://docs.python.org/3.12/library/os.html#os.replace) and [Unicode normalisation](https://www.unicode.org/reports/tr15/). Source documentation describes platform behaviour. It does not establish that proposed production controls have been implemented here.
