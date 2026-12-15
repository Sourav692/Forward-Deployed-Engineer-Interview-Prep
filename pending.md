# Pending items

Last updated: 2026-12-09, 20:50 IST. Statuses were checked against the disk and GitHub during the session. Item numbers are kept from the earlier list.

## Summary

| Status | Count | Items |
|---|---|---|
| Done | 6 | 4, 5, 6, 7, 8, 14 |
| In progress | 3 | 1, 2, 10 |
| Pending | 6 | 3, 9, 11, 12, 13, 15 |

## Done

| # | Item | What was done |
|---|---|---|
| 4 | `ai-engineering-demystified-14-projects` | The `.gitignore` fix is pushed (`97ba319`). The Retail FDE project (ReturnGuard) is on the public repo under `fde_projects/Retail-FDE-Project/` (`8933985`) and listed in the README (`bf75e52`). The upstream project has no licence and carries several security findings (hardcoded demo Keycloak secrets, unauthenticated endpoints); you chose to keep it as is. The upstream clone stays git-ignored under `projects/04_krish_naik_academy/…/Retail-FDE-Project/`. |
| 5 | Hub repo `AI-ENGINEERING-DEMYSTIFIED` | The `chore/hub-repo-cleanup` branch is deleted locally and on GitHub. `test.md` is deleted. |
| 6 | `python-dsa-interview-mastery` | Committed as `614ff34` and pushed to `main`. |
| 7 | `INTERVIEW-PREPARATION` | The `.DS_Store` files are deleted. |
| 8 | `my_skills` | `patternlab-interview-pages` is published (`1889461`) and listed in the README and `SOURCES.md`. `content-write` is dropped because `course-content` replaced it; its zip is at `_backups/content-write-2026-11-08.zip`. The `local-history` branch is saved as `_backups/my_skills-local-history.bundle` and deleted. `main` matches GitHub. |
| 14 | Codex setting `project_doc_max_bytes = 49152` | Set on line 1 of `~/.codex/config.toml`. |

## In progress

| # | Item | Done so far | Still to do |
|---|---|---|---|
| 1 | Repo moves and config paths | The workspace moved to `~/Downloads/10_GitHub_Repos/`. This repo is at `interview-prep/Forward-Deployed-Engineer-Interview-Prep`. The Claude project folders, `~/.claude.json`, the Codex config and `settings.json` point to the new paths. Git works in every repo. | Delete the old `~/Github_Repos/` with `rm -rf ~/Github_Repos` after the session that started there closes (its memory hook keeps recreating it). Start new sessions from the new path. |
| 2 | Saved `.env` copies | The backup `.env` files and the three `.env.tgz` archives are deleted. 140 of 150 variables were already in live `.env` files. The 7 values found nowhere else are in `_backups/env-leftovers-2026-12-09.env` (readable only by you): `OPENROUTER_API_KEY`, `MLFLOW_TRACKING_MODE`, `LANGSMITH_API_KEY`, `LANGSMITH_TRACING`, `GOOGLE_API_KEY`, `NEO4J_URI`, `NEO4J_PASSWORD`. | Move any you still use into a password manager, regenerate the dead ones at the provider, then delete the leftovers file. |
| 10 | `Designing-Multi-Agent-Deep-Search-Systems` | The refactor is on your fork, `Sourav692/Designing-Multi-Agent-Deep-Search-Systems`, branch `refactor/deep-search-cleanup`. `fetch_page` is hardened (`39a8a32`): it rejects private, loopback and link-local addresses and re-checks every redirect hop. All 26 tests pass with `uv run --extra dev pytest`. The upstream repo `To-Data-Beyond` refused the push (403). | Decide: open a pull request against `To-Data-Beyond`, or keep the fork only. Known gap: the address check and the connection are separate lookups, so DNS rebinding is not covered (noted in the code). |

## Pending

| # | Item | Details | Needs |
|---|---|---|---|
| 3 | Delete the config backups | Nine files: `*.bak-regroup`, `*.bak-move` and `*.bak-fdemove` for each of `~/.claude.json`, `~/.codex/config.toml` and `~/.claude/settings.json`. Also `_backups/fix_paths_after_move.py` and `_backups/fix_paths_fde_into_interview_prep.py`. | Wait until the new layout has worked for a day. |
| 9 | `curl-api-debugging-lab` | The README reformat was discarded. `SOLUTION.md` is untracked. Committing it would publish the lab's answer key. | Your decision. Default: keep it local. |
| 11 | CC-12, website integration for the crash courses | Not started. | Your decision on scope. |
| 12 | CC-11 release tarball | `fde-crash-courses-0.1.0-36052e2.tar.gz` was built and verified offline. | Your decision on where to share it. |
| 13 | CC-10 learner pilot | No real learner has run the courses with timings or scores. | A real learner to run it. |
| 15 | Old items (not checked this session) | Model names in the T9.5 and T6.3 READMEs. Whether to purge third-party PDFs from git history. | Checking, then your decision. |

## About this file

`pending.md` is untracked in this repo. It is not ignored and not committed. Keep it local, or move it to `.plan/` (gitignored), so it does not end up in a pull request by accident.
