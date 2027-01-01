# Courses

Five courses, one optional project that joins three of them, and the shared kit those three run on. Each folder has its own README with the full lesson list and setup.

| Course | What you build or learn | Size | On the site |
| --- | --- | --- | --- |
| [RAG & Agents Engineering](#rag--agents-engineering) | LLM applications, from Python and prompting to agents and GraphRAG | 14 parts, 46 modules, 227 lessons, about 216 hours | AI Engineering topic |
| [Staff AI System Design](#staff-ai-system-design) | One enterprise AI platform, grown from an MVP to multi-region | Orientation plus 12 stages | Learn track T18 |
| [Docker for AI Engineers](#docker-for-ai-engineers) | A containerised document assistant | 4 sessions and a capstone, about 11.5 hours | No |
| [Resilient API Integrations](#resilient-api-integrations-with-python) | A ticket-service client that survives failures | 7 core notebooks, 2 optional | No |
| [Messy Data Ingestion](#messy-data-ingestion-for-ai-applications) | A command-line pipeline from mixed exports to clean chunks | 6 sessions of about 90 minutes and a capstone | No |

Hours are the authors' estimates. Nobody has timed learners on the three crash courses yet.

## Which one to start with

- **New to LLM applications:** RAG & Agents Engineering, from module M01. If you already know Python, prompting, LangChain and LangGraph, start at M10.
- **Preparing for a system design round:** Staff AI System Design, from Stage 0.
- **Short on one engineering skill:** pick the matching crash course (Docker, integrations or ingestion). They stand alone, so take them in any order.
- **Finished all three crash courses:** the [combined project](#combined-project-tickets-to-answers).

## RAG & Agents Engineering

Folder: [`rag-agents-engineering/`](rag-agents-engineering/README.md) · [syllabus](rag-agents-engineering/CURRICULUM.md) · [theory index](rag-agents-engineering/THEORY.md)

The parts run in order: foundations, prompt and context engineering, LangChain and LangGraph, RAG ingestion and retrieval quality, agents, agentic RAG, memory, multi-agent systems, MCP and A2A, GraphRAG, fine-tuning, and architecture decisions.

- **Format:** theory pages, 382 notebooks (211 mandatory) and a lab per module. The M10 lab builds a RAG baseline, and later RAG labs report their change against it.
- **Finish with:** one of four [capstones](rag-agents-engineering/capstones/README.md), about 12 hours each.
- **You need:** Python 3.12, uv, and an `OPENAI_API_KEY` for most notebooks. The course has its own environment, separate from the crash courses.
- **Licence:** original content is MIT. Some material keeps third-party terms, listed in [NOTICE.md](rag-agents-engineering/NOTICE.md).

## Staff AI System Design

Folder: [`staff-ai-system-design/`](staff-ai-system-design/README.md) · start at [Stage 0](staff-ai-system-design/stages/00-enterprise-overview/guide.md)

Follow Alice, a procurement analyst, and the platform that answers her supplier questions. Each stage adds one change that a new customer pressure forces: distributed execution, enterprise knowledge, scaling, overload and fairness, security, reliability, evaluation and releases, GPU inference, fine-tuning, multi-region, and finally staff-level platform architecture.

- **Format:** a guide per stage in Markdown and offline HTML, with diagrams, a browser lab, Python labs and architecture decision records.
- **You need:** Python 3.10+ for the labs, standard library only. The simulator checks also need Node.
- **Limits:** the case and its workload, cost and timing figures are illustrative. The labs do not train models, call providers or deploy to a cloud.

## Docker for AI Engineers

Folder: [`docker-for-ai-engineers/`](docker-for-ai-engineers/README.md) · [setup](docker-for-ai-engineers/SETUP.md)

A document assistant starts as a standard-library HTTP server and becomes FastAPI with PostgreSQL and Redis under Compose. Sessions D01 to D04 cover containers, images, networking and storage, and Compose operations.

- **Finish with:** a [capstone](docker-for-ai-engineers/capstone/README.md) in which you write the Dockerfile and the Compose configuration.
- **You need:** a running Docker engine with Compose, plus the shared environment. No AI key: retrieval is keyword matching.

## Resilient API Integrations With Python

Folder: [`resilient-api-integrations/`](resilient-api-integrations/README.md) · [setup](resilient-api-integrations/SETUP.md)

Build one ticket-service client in four phases: make a request you can trust, recover safely, fetch pages and write safely, then combine and explain. It covers failure classification, retry budgets, `Retry-After`, pagination and safe writes.

- **Format:** you edit and check your code inside the notebooks. Notebook 07 is the capstone. Optional notebooks 08 and 09 add resumable checkpoints and debugging practice.
- **You need:** the shared environment. The ticket service is simulated, so there is no account, API key or Docker.

## Messy Data Ingestion for AI Applications

Folder: [`messy-data-ingestion/`](messy-data-ingestion/README.md) · [setup](messy-data-ingestion/SETUP.md)

Build a Python command-line tool that turns mixed fictional exports into traceable documents and reproducible chunks. Sessions I01 to I06 cover source contracts, parsing without silent loss, normalisation, deduplication, safe reruns, and chunking.

- **Finish with:** a [capstone](messy-data-ingestion/capstone/README.md) that runs your tool against a second, different set of files.
- **You need:** basic Python, files and JSON, plus the shared environment. No Docker or API key.

## Combined project: tickets to answers

Folder: [`combined-project/`](combined-project/README.md)

An optional two to three hours after the three crash-course capstones. The integrations client exports tickets, the ingestion pipeline cleans them, and the Docker assistant answers questions from the result, all in one Compose project. The course code is supplied. You write the three functions that connect it, then run the failure drills. Do optional integrations notebook 08 first.

## Shared crash-course setup

[`crash-course-kit/`](crash-course-kit/README.md) is tooling for the Docker, integrations and ingestion courses. They share the Python 3.12 environment at the repository root. From there, run:

```bash
uv sync --locked --group docker --group integrations
uv run --locked --group docker --group integrations crash-course doctor
uv run --locked --group docker --group integrations crash-course setup-filter
```

`setup-filter` strips outputs from the crash-course notebooks when you stage them, and needs running once per clone. To write or change a crash course, read the kit's [authoring contract](crash-course-kit/AUTHORING.md).
