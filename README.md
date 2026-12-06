# Forward-Deployed Engineer Interview Prep

A private, self-contained course for preparing engineers to scope, design, deliver,
and defend production AI systems in Forward-Deployed Engineer interviews.

This repository is intentionally separate from the hands-on AI Engineering course.
It teaches the judgment layer: customer discovery, problem decomposition, system
design, delivery planning, production trade-offs, leadership, and interview execution.

## What is included

Folders are grouped by the kind of material they hold, numbered in study order.

| Folder | What it holds |
|---|---|
| `learn/` | Learn lessons by topic group, track and module, in site order (`start-here/` and `production-ai-engineering/` so far); each folder has a generated README index |
| `00_Start_Here/` | Companion-course pointer |
| `01_Concept_Tutorials/` | Explanatory tutorials: the FDE Handbook, GenAI engineering modules, RAG and agent topic guides, the agentic system design book, system design fundamentals, production judgment, cost and latency |
| `casebook/` | The 33 five-section casebooks shown at /design, one folder per case, with its interview view in `interview-view/` |
| `02_System_Design_Case_Studies/` | The classic design walkthroughs |
| `practice/` | Fill-in worksheets with answer keys: customer discovery (`discovery/`), system design (`system-design/`), and the behavioural worksheets and story bank (`behavioural/`) |
| `03_Practice_Worksheets_and_Keys/` | Problem decomposition bank |
| `interview/` | Mock interviews with scorecards and client simulations (`mock-interviews/`), and the final-week review: eighteen rapid-review modules, memory cards and the interview execution framework (`final-week/`) |
| `05_FDE_Delivery_and_Scoping/` | How the job runs: scoping a project, delivery framework, cross-team delivery, day-to-day |
| `company-prep/` | Company loops: the Blitzy pack in `blitzy/` |
| `09_Study_Plans/` | Study-plan spreadsheets and coverage maps (local only, gitignored) |
| `courses/rag-agents-engineering/` | RAG & Agents Engineering course: 14 parts, 46 modules and their notebooks; published on the site as the AI Engineering topic |
| `10_AI_System_Design/` | Staff AI System Design course: one enterprise AI platform grown from an MVP to a multi-region, staff-level architecture in 13 stages, with guides, browser labs, Python labs and ADRs (site track T18) |
| `archive/` | Files no site page uses, under their old paths: the AI-assisted coding-round kit, the OpenAI packs, the reference library (third-party PDFs and sketchnotes) and retired lesson sources |
| `site/` | The deployable interactive course experience |

## Scope boundary

This repository contains theory, functional architecture, worksheets, answer keys,
case studies, and the delivery website. It does not duplicate notebooks,
application source trees, or project implementations from the AI Engineering course.

Hands-on implementations remain in the companion AI Engineering course and are
referenced at an immutable source revision in [`COMPANION_COURSE.md`](00_Start_Here/COMPANION_COURSE.md).

## Run the course site

```bash
cd site
npm install
npm run check:content
npm run dev
```

The site syncs its source material from `casebook/`, `practice/`, `02_System_Design_Case_Studies/`,
`interview/`, `03_Practice_Worksheets_and_Keys/` and, when present locally, `company-prep/blitzy/`. Generated content under `site/content/` is committed because the
Vercel project is rooted at `site/`.

## Versioning

The course follows semantic versioning. While extraction and curriculum cleanup are
in progress, releases start at `v0.x`. A `v1.0.0` release means the module sequence,
assessment model, and delivery site are ready for paid learners.

## Privacy

This is a private course repository. Raw client stories, unredacted source material,
local credentials, and ignored purchased binaries are not committed automatically.
Private visibility does not replace deliberate data minimization.
