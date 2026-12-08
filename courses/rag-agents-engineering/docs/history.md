# Course history

Moved out of `AGENTS.md` on 8 December 2026 to keep the agent instructions short. Nothing here is a current rule.

## How the migration transformed files (history)

What `migrate.py` did to every file it copied into the v1 `course/` tree (`course/<part>/<module>/<folder>/`, folders `notebooks`, `optional`, `exercises`, `projects`). Phase 6 moved those files into the part folders at the same depth, so the paths and companion files below still explain what you see.

- **Depth:** notebooks moved from `modules/<m>/notebooks/` to `course/<part>/<module>/<folder>/`, one level deeper. `../../../data/`, `../../../src` and `../../../docs/` were rewritten to the new depth; source docs went to `docs/source/<key>/`.
- **Links and `%run`:** relative links and `%run` targets that point to another source notebook, module README or asset were rewritten to the new course path. Links to content outside the course (e.g. the planned CacheRAG module) point to the source repo on GitHub.
- **Companion files:** non-notebook files that sit beside a notebook in the source (`helper_functions.py`, `hotel_common.py`, `evaluation/`, `docker-compose.yaml`, …) were copied beside it, so imports work unchanged.
- **Assets:** `modules/<m>/assets/` from every contributing source module was merged into the destination module's `assets/`.
- **Shared code:** `src/helpers/` was identical in 05, 08, 09 and 10. `src/rag_paths.py` comes from 05; its asset roots point at the part folders.
- **Data:** `data/` from all repos was merged (only the READMEs collided; they are archived as `docs/source/<key>/data-README.md`).
- **Environment:** `.env.example` is the union of the source repos' files, each key annotated with the repos that use it.
- **RAG Techniques helpers** live once, in `src/rag_techniques/` (`helper_functions.py`, `evalute_rag.py`). The copies beside the notebooks are one-line shims that re-export them, so `from helper_functions import *` and `from evaluation.evalute_rag import *` work unchanged. Fix helpers in `src/rag_techniques/`, never in a shim.

## The v2 restructure (history)

Phases 0 to 6 turned the 45-module v1 course into the 46-module v2 course in part folders. Their plans (`plan/`), the scripts that ran them (`plan/make_curriculum_v2.py`, `plan/switch_v2.py`, `scripts/restructure_part.py`) and the v1-to-v2 change list (`CURRICULUM.v2.md`) are deleted; git history has them. Still open from that plan: the 46 lab solutions have never been run, so every lab README reports its results as *pending run*. What moved: lessons 24.5, 37.4 and 37.6 became the new M26, old M05 to M26 dropped one number, old M04 became M45 and old M45 became M46.

