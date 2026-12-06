# fdp-lesson-page-builder (standalone)

Converts a lesson from forwarddeployedprep.com (or any lesson HTML/markdown
you give the agent) into the fixed "Forward Deployed Prep" interview-guide
page: one self-contained HTML file, spec-sheet design system, SVG pipeline
diagrams, sticky TOC, interactive cost calculator.

## Install — Claude Code

```bash
mkdir -p ~/.claude/skills
unzip fdp-lesson-page-builder-standalone.zip -d /tmp/fdp-skill
cp -r /tmp/fdp-skill/fdp-lesson-page-builder-standalone ~/.claude/skills/fdp-lesson-page-builder
```

Claude Code picks it up automatically from `~/.claude/skills/` (personal,
all projects) or from `.claude/skills/` inside a repo (project-scoped).
Invoke with "convert this lesson into the guide format" or the other
trigger phrases in SKILL.md's description.

## Install — Codex CLI

If your Codex version supports skills:

```bash
cp -r fdp-lesson-page-builder-standalone ~/.codex/skills/fdp-lesson-page-builder
```

Otherwise, point your AGENTS.md at it — see `AGENTS.md` in this folder for
the exact line.

## Files

- `SKILL.md` — the skill: design contract, build + verification workflow
- `assets/template.html` — the approved starting template (copy per build)
- `examples/01–03_*.html` — three finished, visually verified pages
- `scripts/verify.sh` — link-uniqueness + sanity checks; the visual render
  step uses whatever screenshot capability your agent has
- `AGENTS.md` — pointer snippet for Codex AGENTS.md installs

## Requirements

Any agent that can read/write files and (ideally) render a screenshot for the
visual verification pass. No Genspark-specific tooling is required — the
sandbox-specific commands from the original version were replaced with
portable equivalents.
