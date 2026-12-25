# Filing Issues as an AI Agent

If you are an automated coding or video-production agent (Claude Code, Codex, Cursor, OpenClaw, WorkBuddy, etc.) reporting a bug, broken skill link, schema mismatch, or CLI failure in **Dramake**, follow this contract so maintainers can reproduce and fix it in one pass:

## Required Information

1. **Client & Install Method**: e.g. `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-wan3`, Claude `/plugin`, Codex `codex plugin`, Cursor `/add-plugin`, or git clone + commit SHA.
2. **Affected Surface**: exact file path (`skills/dramake-*/SKILL.md`, `scripts/render_roughcut.py`, `plugin.json`, `shot-manifest.json`, etc.).
3. **Exact Command & Exit Code**: full command executed from repo root (or isolated skill directory) plus complete `stderr` / `stdout`.
4. **Environment**: `python3 --version`, `ffmpeg -version` (first line), OS.
5. **Sanitized Input Only**:
   - Strip all API keys, bearer tokens, signed URLs, and private user directories before posting.
   - Use relative paths and minimal 2–3 row CSV/JSON snippets.

## Recommended Local Pre-Check Before Opening an Issue

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_bilingual.py
python3 scripts/package_skill.py --verify
```

Use the **Agent / Skill Spec Issue** form (`agent-spec-issue.yml`) when creating the GitHub issue.
