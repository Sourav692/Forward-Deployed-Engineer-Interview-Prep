# Messy Data Ingestion for AI Applications

Build a Python CLI that turns mixed fictional exports into traceable documents and reproducible chunks. Preserve meaning, identity, timestamps and access scope. All six sessions have authored materials. Final course packaging and cumulative interview assessment remain separate tasks, and personal timing is deferred. These files have no site routes or imports.

Start with [setup commands](SETUP.md) and follow I01 through I06. Basic Python, files and JSON are prerequisites. Each provisional 90-minute block combines theory, guided observation, independent implementation/debugging and spoken practice. Record actual time later using [the measurement instructions](MEASUREMENTS.md).

| Session | Topic | Materials |
| --- | --- | --- |
| I01 | [Source schema and policy](sessions/01-schema/README.md) | Field dictionary, profiling, explicit source contract |
| I02 | [Parsing without silent loss](sessions/02-parsing/README.md) | Located iterators, record errors and failed remainders |
| I03 | [Normalisation and drift](sessions/03-normalization/README.md) | Unicode, structure, dates, aliases and changed types |
| I04 | [Scoped identity and deduplication](sessions/04-identity-deduplication/README.md) | Stable revisions, duplicate lineage and review candidates |
| I05 | [Validation and safe reruns](sessions/05-validation-reruns/README.md) | Disjoint counts, quarantine and complete snapshot publication |
| I06 | [Chunking and independent CLI](sessions/06-chunking-export/README.md) | Metadata-preserving chunks, changed contract and capstone |

Every session has complete Markdown/offline HTML theory, a learner/reference notebook pair, Python starter/reference files, fixtures, behaviour checks, hints and four reserved interview cards. Later labs explicitly supply reviewed earlier checkpoints. A missing candidate never falls back to its own solution. Keep references closed during an independent attempt.

The [shared fictional corpus](corpus/README.md) flows through parsing, normalisation, identity and export. Its [expected outputs](corpus/expected/) are paired with independent count, scope, coverage, identity and fault checks. The [capstone](capstone/README.md) adds a different acceptance fixture and [unfamiliar-code review](interview/code-review/README.md). The [24-card bank](interview/questions.md) keeps its [answer index](interview/answer-key.md) separate.

[Optional incremental and memory experiments](experiments/README.md) follow the core. They emit scoped index intent and measure reader allocations without claiming external deletion or bounded full-pipeline memory. Read [source coverage and guarantee limits](REFERENCES.md) before defending production behaviour. The original source files remain unchanged.

Use the [cumulative mock](interview/mock-interview.md), [rubric](interview/rubric.md), [blank scorecard](interview/scorecard-template.md), and [remediation map](interview/remediation.md) after the capstone. The proposed gate requires observed independent evidence and remains uncalibrated. Human timings and scores stay blank until observed.
