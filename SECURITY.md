# Security Policy

## Supported Versions

Security fixes are applied to the latest `main` branch and latest tagged release (`v1.2.x`).

| Version | Supported |
| --- | --- |
| `1.2.x` (`main`) | Yes |
| `< 1.2.0` | No — please upgrade to the latest release |

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities (for example: FFmpeg/CLI argument injection, path traversal in manifest importers/exporters, XSS in generated `storyboard.html`, or accidental credential leakage).

Instead, report privately via **GitHub Private Vulnerability Reporting** (`Security -> Advisories -> Report a vulnerability` on [xixihhhh/ai-short-drama-skill](https://github.com/xixihhhh/ai-short-drama-skill/security/advisories)).

Please include:
- Affected script, skill, or template path;
- Minimal reproducible command or sanitized input file;
- Expected vs. actual security impact.

We aim to acknowledge reports within 72 hours and publish a coordinated fix + advisory once verified.

## Security Boundaries of Dramake

- **Zero bundled secrets or telemetry**: Dramake never stores API keys, tokens, or signed URLs inside manifests (`shot-manifest.json`, `model-card.yaml`, CSV templates, or `dist/dramake.skill`).
- **Portable project-relative paths**: `shot-manifest.json` and `edit-timeline.csv` should never embed private home paths, `..` traversal paths, or temporary signed URLs.
- **Offline HTML hardening**: `render_roughcut.py` escapes embedded HTML and JSON payloads (`</`, HTML entities, `javascript:`/`vbscript:` schemes) and embeds zero remote CDN scripts in `storyboard.html`.
- **Subprocess safety**: Local scripts invoke `ffmpeg` / `ffprobe` strictly via argument lists (`shell=False`) and restrict `ffprobe` protocol whitelists (`file,pipe`) during media verification.
- **Third-party MCP / model providers**: Any paid video API, web UI, or MCP server you connect is selected and authorized explicitly by you; review each provider's upload visibility and retention policy before submitting footage.
