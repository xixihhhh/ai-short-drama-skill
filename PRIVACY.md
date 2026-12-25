# Privacy & Data Flow

Dramake is a **local-first, provider-neutral** Agent Skill pack and offline Python/FFmpeg toolchain. Dramake itself collects **zero telemetry, zero analytics, and zero account data**.

## What Runs Where

| Component / Action | Where It Runs | Network / Cloud Uploads | Credentials Needed |
| --- | --- | --- | --- |
| **Skill docs & production planning** (`SKILL.md`, 24 guides, 18 templates) | Inside your chosen AI Agent client (Claude Code, Codex, Cursor, OpenClaw, etc.) | Sent only to the LLM provider configured in your Agent client | None from Dramake |
| **`init_project.py` / `estimate_cost.py` / `validate_plan.py`** | 100% local (Python 3 stdlib + local `ffprobe`) | **None (0 network calls)** | None |
| **`render_roughcut.py` (`roughcut.mp4`, `storyboard.html`, `edit.edl`, `jianying/`, `shot-manifest.json`)** | 100% local (Python 3 + local `ffmpeg` / `ffprobe`) | **None (0 network calls; `storyboard.html` has 0 CDNs)** | None |
| **`check_export.py` & `reference_frames.py`** | 100% local (Python 3 + local `ffmpeg` / `ffprobe`) | **None (0 network calls)** | None |
| **Offline `storyboard.html` annotations & revision prompts** | 100% local inside your browser (`file://`) | **None** — notes stay in browser memory until you explicitly click Copy | None |
| **Optional: Self-hosted local models** (e.g., LTX-2.5, KittenTTS 2 Mini, Ollama) | 100% on your local machine / private GPU | None after model weights download | None |
| **Optional: User-chosen cloud video/image/TTS APIs** (Wan 3, Seedance 2.5, MiniMax H3, Kling 3 Omni, etc.) | External provider explicitly selected by you | Prompts, reference images, audio, or video clips **only when you explicitly authorize upload & spend** | Your own provider API keys (never saved in Dramake files) |
| **Optional: Sibling MCP bridges** (`clipforge-mcp`, `hotclip-mcp`) | Local Node.js process (`npx`) | Local by default; remote only if you configure an external LLM/video endpoint | Optional BYOK env vars |
| **GitHub Pages Demo Site** (`docs/index.html`, `docs/zh.html`) | Static HTML hosted on GitHub Pages | Zero third-party analytics, zero cookies; uses `localStorage` only for Dark/Light theme preference | None |

## Manifest Hygiene Rules

- Never place API keys, bearer tokens, private home directory paths, or expiring signed URLs inside `shot-manifest.json`, `model-card.yaml`, `generation-jobs.csv`, or `edit-timeline.csv`.
- Before uploading actor faces, customer products, or unreleased scripts to any third-party video generator, verify upload visibility and retention policies using Dramake's authorization checklist (`skills/dramake/references/en/authorization-and-batch.md`).
