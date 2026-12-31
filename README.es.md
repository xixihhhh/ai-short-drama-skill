<!-- Open AI Video Suite -->
> Para Agentes de IA: lee primero [install.md](install.md)

<div align="center">

**[Hub](https://xixihhhh.github.io/) · [HotClip](https://github.com/xixihhhh/hotclip) · **Dramake** · [ClipForge](https://github.com/xixihhhh/clipforge)** — *Open AI Video Suite*

<p>
  <img src="docs/brand/icon.svg" alt="Dramake" width="64" height="64">
</p>

# Dramake

### Convierte un texto en un cortometraje o microdrama con IA coherente y listo para publicar

Un paquete de Agent Skills de nivel director, neutral respecto al proveedor, más un servidor MCP local sin dependencias externas para creadores independientes y equipos de producción. Parte de una premisa, novela, guion o metraje existente con controles explícitos de historia, identidad, física, sonido, presupuesto y entrega.

**[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)**

**[Demo en vivo](https://xixihhhh.github.io/ai-short-drama-skill/)** · [Prueba 30s](#quick-try) · [Instalación](#quick-start) · [12 Skills](#modular-skills) · [MCP y Herramientas](#toolchain) · [6 Packs](#examples) · [Evaluación](docs/evaluation.md) · [Ecosistema](#ecosystem)

<p>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml"><img src="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/releases/latest"><img src="https://img.shields.io/github/v/release/xixihhhh/ai-short-drama-skill?style=flat-square&amp;color=7c3aed" alt="Release"></a>
  <a href="skills/dramake/SKILL.en.md"><img src="https://img.shields.io/badge/Skill-v1.6.1-2563eb?style=flat-square" alt="Skill v1.6.1"></a>
  <a href="mcp/README.md"><img src="https://img.shields.io/badge/MCP-9_Tools_Zero--Dep-14b8a6?style=flat-square" alt="MCP 9 Tools Zero-Dep"></a>
  <a href="skills.sh.json"><img src="https://img.shields.io/badge/skills.sh-dramake-6366f1?style=flat-square" alt="skills.sh"></a>
  <a href="https://xixihhhh.github.io/ai-short-drama-skill/"><img src="https://img.shields.io/badge/Live_Demo-GitHub_Pages-10b981?style=flat-square" alt="Live Demo"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111827?style=flat-square" alt="MIT License"></a>
</p>

<br>

<a href="https://xixihhhh.github.io/ai-short-drama-skill/"><img src="assets/dramake-cover.en.svg" alt="Dramake conecta texto, guion, storyboard, generación de video con IA, doblaje, edición y control de calidad" width="100%"></a>

<br><br>

<a href="https://xixihhhh.github.io/ai-short-drama-skill/#sample"><img src="assets/last-letter-preview.gif" alt="The Last Letter — vista previa animada del corto 9:16 de 8s incluido" width="520"></a>

**[Ver en HD con sonido en el Demo](https://xixihhhh.github.io/ai-short-drama-skill/#sample)** · **[Descargar MP4 (8s, 9:16)](examples/last-letter/media/last-letter.mp4?raw=true)** · [Guía paso a paso](examples/last-letter/README.en.md) · [SRT Inglés](skills/dramake/assets/examples/last-letter/last-letter.en.srt) · [SRT Chino](skills/dramake/assets/examples/last-letter/last-letter.zh.srt)

</div>

> Dramake no es un montón de prompts sueltos. Integra guion, biblia de personajes y utilería, puesta en escena espacial, enrutamiento de modelos, sonido, control de gasto, QA anti-slop y entrega a editores NLE en una sola línea de producción trazable, logrando una verdadera película en lugar de clips inconexos.

Diseñado para **Claude Code**, **OpenAI Codex**, **Cursor**, **OpenClaw**, **WorkBuddy** y cualquier cliente compatible con `SKILL.md` / Agent Skills o servidores MCP stdio. Funciona para TikTok, YouTube Shorts, Reels, Douyin, Hongguo Short Drama y Bilibili en acción real, cortos independientes, antologías, series, mascotas, animación/motion comics y narrativa de marca. El usuario siempre elige la plataforma, API, servidor MCP y modelo.

[Comprueba los doce perfiles](skills/dramake/references/en/model-storyboards.md) de HappyWan (Wan 4.0, 45s/70 refs), Seedance 2.6 / Flash, MAGI-2 / MAGI-2.5, Meta Muse Video 2, Veo 3.1, Vidu Q3, LTX-2, Wan 3.0, Kling 4.5 y MiniMax H3 (con bloqueo automático de la API retirada de Sora), prueba el [Laboratorio de Animatic Interactivo](https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html) y optimiza presupuestos por niveles con `budget_router.py` (tarifas de referencia configurables mediante `--rates` y exportación con IDs oficiales de modelo). [Aplica el parche](skills/dramake/references/en/episode-continuity.md#review-and-apply-a-patch) a una copia y vuelve a validarla.

<a id="quick-try"></a>

## Prueba Offline en 30 Segundos (Sin Claves API)

Sin claves en la nube ni créditos pagos: solo Python 3 + FFmpeg. Edita una línea en [`examples/quick-try/subtitles.srt`](examples/quick-try/subtitles.srt) o ajusta un corte en [`examples/quick-try/edit-timeline.csv`](examples/quick-try/edit-timeline.csv) y ejecuta:

```bash
python3 scripts/render_roughcut.py \
  --timeline examples/quick-try/edit-timeline.csv \
  --out-dir /tmp/dramake-try
```

Abre `/tmp/dramake-try/storyboard.html` en tu navegador para inspeccionar:
- **Reproductor 9:16 en marco móvil** con `roughcut.mp4` local y subtítulos sincronizados;
- **Zonas seguras por plataforma** (`Douyin` / `TikTok` / `Reels` / `Shorts`) para comprobar que subtítulos y rostros no chocan con la interfaz;
- **Botón "Copy Revision Prompt for Agent"** que convierte tus notas por plano en un prompt estructurado de reparación;
- Exportación lista de `edit.edl`, proyecto `jianying/` (CapCut/Jianying) y contrato unificado `shot-manifest.json` (`schema_version: "1.0"`).

Consulta la guía completa en [`examples/quick-try/README.en.md`](examples/quick-try/README.en.md).

**[Revisa la continuidad entre episodios](skills/dramake/references/en/episode-continuity.md)** · Comprueba el vestuario, las heridas, la utilería y las voces. Cada frase que cruza un corte conserva su ID en `dialogues.v1.json` para RevCut y CutBridge.

<a id="quick-start"></a>

## Inicio Rápido en 1 Minuto e Instalación Multi-Agente

| Cliente / Ecosistema | Manifiesto Nativo | Instalación / Ejecución en Una Línea |
|---|---|---|
| **Universal (`skills.sh`)** | [`skills.sh.json`](skills.sh.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| **Claude Code** | [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) + [`plugin.json`](.claude-plugin/plugin.json) | `/plugin marketplace add xixihhhh/ai-short-drama-skill` y luego `/plugin install dramake@dramake` |
| **OpenAI Codex** | [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json) + [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) | `codex plugin add xixihhhh/ai-short-drama-skill` |
| **Cursor** | [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json) + [`plugin.json`](.cursor-plugin/plugin.json) | `/add-plugin xixihhhh/ai-short-drama-skill` |
| **OpenClaw / ClawHub** | [`.clawhub/manifest.json`](.clawhub/manifest.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| **MCP Local (`dramake-mcp`)** | [`mcp/server.json`](mcp/server.json) + [`mcp/dramake_mcp.py`](mcp/dramake_mcp.py) | `python3 mcp/dramake_mcp.py` (stdio JSON-RPC 2.0, cero paquetes externos) |
| **WorkBuddy / Offline** | [`dist/dramake.skill`](dist/dramake.skill?raw=true) · [`plugin.json`](plugin.json) | Descarga `dist/dramake.skill` (< 300 KB) o importa `skills/dramake/` |

Guía completa de instalación y diagnóstico para agentes: **[`install.md`](install.md)**.

### Brief de Dirección Listo para Copiar y Pegar

```text
Use Dramake to turn the story below into a 90-second live-action family short.
Check that a cold viewer can understand the story before producing the script,
character/prop canon, spatial blocking, storyboard, model/cost route, dubbing plan,
and QA criteria. Deliver 9:16 for TikTok/Reels at 720p. Do not generate a dependent block
until its parent passes narrative, identity, physics, and audio review.
```

También puedes entrar en una sola etapa: adaptación de novela, diagnóstico narrativo, reparación de diálogos estáticos, unificación de voces, montaje preliminar offline, auditoría de cortes o reparación puntual de un plano.

<a id="modular-skills"></a>

## Paquete Modular de 12 Skills Independientes

Instala el paquete completo `dramake` / `dramake-en` o instala cualquiera de los 11 sub-skills **autocontenidos y sin enlaces rotos** de forma independiente:

| Skill | Especialidad | Instalación Independiente |
|---|---|---|
| [`dramake`](skills/dramake/SKILL.md) | Pipeline completo de dirección (chino por defecto + `SKILL.en.md` + 24 guías + scripts) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| [`dramake-en`](skills/dramake-en/SKILL.md) | Punto de entrada completo en inglés por defecto | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| [`dramake-novel-adapt`](skills/dramake-novel-adapt/SKILL.md) | Novela / IP / sinopsis → beats por episodio, ganchos y memoria de serie | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-novel-adapt` |
| [`dramake-character-bible`](skills/dramake-character-bible/SKILL.md) | Biblias consistentes de personajes, utilería recurrente, voces y grafo de referencias | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-character-bible` |
| [`dramake-storyboard`](skills/dramake-storyboard/SKILL.md) | Bloques de doble escala temporal, puesta en escena, plan de planos y compilador de prompts | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-storyboard` |
| [`dramake-seedance25`](skills/dramake-seedance25/SKILL.md) | Seedance 2.5 multimodal, diálogos con audio nativo de 15–30s y edición/extensión puntual | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-seedance25` |
| [`dramake-wan3`](skills/dramake-wan3/SKILL.md) | HappyWan (Wan 4.0, 2–45s / 70 refs) y Wan 3.0 / 3.0 Prime bloques largos R2V | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-wan3` |
| [`dramake-minimax-h3`](skills/dramake-minimax-h3/SKILL.md) | MiniMax H3 / H3 Max insertos de alto movimiento y puentes primer/último fotograma | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-minimax-h3` |
| [`dramake-magi2`](skills/dramake-magi2/SKILL.md) | Sand.ai MAGI-2 (20 refs) y MAGI-2.5 (70 refs, `video_edit`/`video_extend`) multicorte 1080p 25fps | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-magi2` |
| [`dramake-muse2`](skills/dramake-muse2/SKILL.md) | Meta Muse Video 2 diálogo 4–30s, `continue-video` y aviso de reescalado desde 720p nativo | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-muse2` |
| [`dramake-anti-slop-review`](skills/dramake-anti-slop-review/SKILL.md) | QA de 4 compuertas: física, continuidad, comedia sin sonido y entregables limpios | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-anti-slop-review` |
| [`dramake-delivery-qa`](skills/dramake-delivery-qa/SKILL.md) | Revisión pre-publicación, diff de cortes, montaje offline/EDL/Jianying y `shot-manifest.json` | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-delivery-qa` |

La compatibilidad nunca te ata a un proveedor de pago: tu agente se conecta a la web, API, servidor MCP o modelo local que elijas.

<a id="toolchain"></a>

## Herramientas Offline y Servidor MCP Sin Dependencias

Cada script corre localmente solo con la biblioteca estándar de Python 3 (y FFmpeg/ffprobe para video), **sin claves API**. Las 9 herramientas también están disponibles por stdio JSON-RPC 2.0 mediante **[`dramake-mcp`](mcp/README.md)** (`python3 mcp/dramake_mcp.py`, cero paquetes pip):

| Script CLI y Herramienta MCP | Propósito | Comando Directo |
|---|---|---|
| **`init_project.py`** · `init_project` | Crea estructura según alcance (`script`, `pack`, `full`), separa `deliverables/` de `qa/` y limpia tablas QA (`--clean-script`) | `python3 scripts/init_project.py my-drama --scope pack --lang en --clean-deliverable` |
| **`validate_plan.py`** · `validate_plan` | Valida las 13 plantillas CSV entre sí y con `--delivery` verifica archivos locales, velocidad, disolvencias emparejadas y `output_sha256` | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **`validate_plan.py`** · `validate_plan` | Comprueba los límites y genera instrucciones por tiempo. | `python3 scripts/validate_plan.py --model-shots skills/dramake/assets/examples/model-shots.json --report-json -` |
| **`validate_plan.py`** · `continuity_patch` | Propone cambios por plano. El ejemplo con errores devuelve el código 1. | `python3 scripts/validate_plan.py --continuity-bible skills/dramake/assets/examples/continuity-conflicts.json --continuity-patch output/repair.json` |
| **`estimate_cost.py`** · `estimate_cost` | Calcula peticiones y presupuesto mínimo, esperado y tope desde `cost-plan.csv` antes de gastar | `python3 scripts/estimate_cost.py skills/dramake/assets/templates/cost-plan.csv` |
| **`render_roughcut.py`** · `render_roughcut` | Con `--out-dir` genera `roughcut.mp4`, `storyboard.html` en marco móvil offline, `edit.edl`, `jianying/` y `shot-manifest.json` v1.0 | `python3 scripts/render_roughcut.py --timeline examples/quick-try/edit-timeline.csv --out-dir /tmp/dramake-try` |
| **`check_export.py`** · `check_export` | Control técnico pre-entrega: orientación real (rotación + SAR), pista de audio, subtítulos SRT UTF-8 y comparación de cortes PySceneDetect | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.en.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **`reference_frames.py`** · `reference_frames` | Genera hojas de contacto paginadas de 12 fotogramas con código de tiempo hasta el último cuadro y extrae el fotograma final exacto | `python3 scripts/reference_frames.py sheets skills/dramake/assets/examples/edit-handoff/reference.mp4 /tmp/review.jpg` |

## En Qué Se Diferencia de Alternativas Similares

| Alternativa habitual | Resultado típico | Diferencia de Dramake |
|---|---|---|
| **Colección de prompts de video** | Planos sueltos sin memoria de obra completa | Rastrea trama, conocimiento de personajes, vestuario, utilería, fases de acción, voz y audio |
| **Web de texto-a-video en un clic** | El proveedor decide modelo, coste y reintentos | Neutral: modelo, superficie, nivel de calidad y autorización de gasto van separados |
| **Lotes de clips de 5 segundos** | Decenas de fragmentos pegados como collage | Separa `generation_block` largos (8–30s) de `edit_beat` ágiles (2–8s) |
| **Consistencia solo de rostro** | Cara parecida pero ropa, móvil, utilería y voz cambian | Canon a largo plazo + estado transitorio aceptado + una autoridad por dimensión |
| **Generar todo en paralelo** | Un bloque padre roto contamina a todos sus hijos | Paraleliza solo tareas independientes; los bloques dependientes esperan aprobación real del padre |
| **Revisar solo nitidez visual** | Cuadros bonitos con historia ilegible y audio roto | Cuatro compuertas independientes: narrativa, identidad/estilo, física/continuidad y audio |
| **"Premium" como cheque en blanco** | Reintentos infinitos y gasto descontrolado | Calidad nunca implica permiso de gasto; presupuesto, subidas y reintentos requieren aprobación |

<a id="workflow"></a>

## Del Texto al Corte Final

| Etapa | Qué hace Dramake | Compuerta de aceptación |
|---|---|---|
| **01 Historia** | Extrae protagonista, deseo, obstáculo, escalada, siembra y giro | Un espectador nuevo puede explicar objetivo, decisión activa y resultado |
| **02 Memoria y Canon** | Fija personajes, vestuario, utilería recurrente, placas de texto, voces y hechos de serie | Una autoridad por dimensión; cero conflictos cronológicos o de conocimiento |
| **03 Espacio y Dirección** | Diseña anclas espaciales, recorridos, intención, giro de valor, beats y cámara | Toda acción tiene trayectoria alcanzable; cada plano responde "¿por qué?" |
| **04 Enrutamiento** | Verifica esquemas en vivo y asigna bloques a Wan 3, Seedance 2.5, MiniMax H3, Kling 3 Omni o local | Calidad y autorización de gasto permanecen separadas |
| **05 Ejecución Idempotente** | Envía, consulta, recupera timeouts `unknown` y registra linaje con `idempotency_key` | Cero cobros duplicados; cada clip remite a su petición exacta |
| **06 QA Anti-Slop** | Revisa hojas de 12 cuadros, física en cámara lenta, comedia sin audio y ASR/A-B de voz | Los bloques hijos se desbloquean solo tras evidencia directa del padre |
| **07 Montaje y Entrega** | Valida `--delivery`, exporta montaje/tablero móvil/EDL/Jianying/`shot-manifest.json` y corre `check_export.py` | Imagen, narrativa, audio, cortes y subtítulos superan control técnico y humano |

<a id="model-routing"></a>

## Enrutamiento de Modelos Sin Atadura a Plataformas

Verifica siempre duración máxima, límites de referencias, audio nativo, resoluciones, precios y retención de datos en tu plataforma activa antes de pagar.

| Familia de modelo | Mejor rol inicial | Restricciones clave y cuidados |
|---|---|---|
| **Wan 3 / 3.0 Prime** | Bloques narrativos multi-beat de 20–30s, diálogo nativo R2V multihablante, 720p/1080p | Exclusividad entre R2V y primer/último cuadro; el video de entrada consume el tope de 30s; revisar deriva tardía |
| **Seedance 2.5** | Diálogos multimodales de alto valor (15–30s), continuidad de voz y reparaciones `edit`/`extend` | Un rol por referencia para evitar sobrecarga; suprimir BGM no diegética |
| **Seedance 2.0 / Fast** | Transiciones/diálogos equilibrados de 4–15s (`2.0`) y pruebas económicas (`2.0 Fast`) | Más costuras externas en obras largas; nunca omitir QA final en tomas Fast |
| **MiniMax H3 / H3 Max** | Insertos héroe de alto movimiento (4–15s), picos de impacto, 2K selectivo y puentes clave | Concentrar presupuesto en planos clave en lugar de cobertura ordinaria |
| **Kling 3 Omni** | Vinculación de elementos (5–15s), clips multi-plano internos y puentes por fotogramas clave | Los agregadores varían en parámetros; controlar carga interna y verificar cortes |
| **LTX-2.5 (Autoalojado)** | Prueba local I2V audiovisual desde primer cuadro (LTX-2.x Community License) | Ejecutar A/B de un plano midiendo VRAM, latencia y sincronía labial antes de escalar |
| **KittenTTS 2 Mini (CPU)** | Pruebas locales de narración en CPU sin nube en 16 idiomas | Usar pesos int4 en pista aislada; elegir modelo dedicado aparte para mandarín |

Tarjetas iniciales sin secretos: [`model-card.wan3.example.yaml`](skills/dramake/assets/templates/model-card.wan3.example.yaml) · [`model-card.seedance25.example.yaml`](skills/dramake/assets/templates/model-card.seedance25.example.yaml).

<a id="ecosystem"></a>

## Ecosistema y Matriz MCP de Tres Repositorios

Dramake completa el triángulo MCP de **Open AI Video Suite**, conectado mediante el contrato unificado **`shot-manifest.json` v1.0** (`tracks[]` `{id, kind, label}`, `shots[]` exclusivamente visuales con `media_kind`, `audio_events[]` separados y `extensions.dramake`). Ver [`mcp/README.md`](mcp/README.md) y [`mcp-bridges.md`](skills/dramake/references/en/mcp-bridges.md):

| Repositorio | Servidor MCP | Comando de Inicio | Papel en el Flujo |
|---|---|---|---|
| **Dramake** (este repo) | **[`dramake-mcp`](mcp/README.md)** ([`server.json`](mcp/server.json)) | `python3 mcp/dramake_mcp.py` | Servidor local sin dependencias (9 herramientas): scaffolding, QA 13-CSV/`--delivery`, animatics offline, enrutamiento de presupuesto, montaje/móvil/Jianying/EDL y `shot-manifest.json` v1.0 |
| **[ClipForge](https://github.com/xixihhhh/clipforge)** | `clipforge-mcp v0.3.2` | `npx -y --package https://github.com/xixihhhh/clipforge/releases/download/v0.13.2/clipforge-mcp-0.3.2.tgz clipforge-mcp` | Síntesis stock/TTS sin claves, narrativas de producto fiel, subtítulos y matrices A/B N×M |
| **[HotClip](https://github.com/xixihhhh/hotclip)** | `hotclip-mcp v0.39.0` | `npx -y https://github.com/xixihhhh/hotclip/releases/download/v0.39.0/hotclip-mcp-0.39.0.tgz` | Transcripción ASR local, extracción de highlights, reencuadre 9:16 y SRT bilingües editables |

También se integra con **`ffmpeg-skill` y NLEs**: lleva `shot-manifest.json`, `edit.edl` (CMX 3600) y `jianying/` directo a FFmpeg (`-16 LUFS`, mezclas J/L cut), CapCut/Jianying, OpenCut o DaVinci Resolve.

<a id="examples"></a>

## 6 Packs de Producción Ejecutables

Los **6 Packs de Producción** (además del [Pack Rápido de 30s](examples/quick-try/README.en.md)) incluyen manifiestos verificados por CI que pasan `validate_plan.py` offline justo tras clonar. Los packs 1–2 incluyen metraje local real para `--delivery` y QA de exportación; los packs 3–6 incluyen manifiestos CSV completos (`block-manifest.csv`, `shot-plan.csv`, `edit-timeline.csv`) sin presentar clips no revisados como películas terminadas:

| # | Pack de Producción | Formato y Artefactos Incluidos | Comando Offline Verificado |
|---|---|---|---|
| **1** | **[*The Last Letter*](examples/last-letter/README.en.md)** | MP4 local 8s 9:16, storyboard, SRT bilingües, `scenes.csv` y manifiestos `--delivery` | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.en.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **2** | **[Entrega Editada Revisada](examples/edit-handoff/README.en.md)** | 36s de media local, velocidad 1.25x + `dissolve:0.5`, `output_sha256` y hojas de 12 cuadros | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **3** | **[Drama Familiar en Acción Real (90s)](examples/live-action-90s/README.en.md)** | *The Unclaimed Dinner*: 4 bloques, 14 planos, timeline 90s y `cost-plan.csv` | `python3 scripts/validate_plan.py --block-manifest examples/live-action-90s/block-manifest.csv --shot-plan examples/live-action-90s/shot-plan.csv --timeline examples/live-action-90s/edit-timeline.csv --cost examples/live-action-90s/cost-plan.csv` |
| **4** | **[Corto de Mascotas Realista (90s)](examples/standalone-90s/README.en.md)** | *The Cats Steal Back the Sun*: 3 bloques, 12 planos con vectores físicos y gags sin audio | `python3 scripts/validate_plan.py --block-manifest examples/standalone-90s/block-manifest.csv --shot-plan examples/standalone-90s/shot-plan.csv --timeline examples/standalone-90s/edit-timeline.csv` |
| **5** | **[Episodio de Antología](examples/anthology-episode/README.en.md)** | *Night Shift Lost-and-Found*: 4 bloques, 15 planos, placa `TP_TICKET_01` y bloqueo de voces | `python3 scripts/validate_plan.py --block-manifest examples/anthology-episode/block-manifest.csv --shot-plan examples/anthology-episode/shot-plan.csv --timeline examples/anthology-episode/edit-timeline.csv` |
| **6** | **[Drama Serializado](examples/serialized-episode/README.en.md)** | *Ten Minutes Before Closing*: 4 bloques, 14 planos y `story-memory.csv` entre episodios | `python3 scripts/validate_plan.py --block-manifest examples/serialized-episode/block-manifest.csv --shot-plan examples/serialized-episode/shot-plan.csv --timeline examples/serialized-episode/edit-timeline.csv --story-memory examples/serialized-episode/story-memory.csv` |

<a id="docs"></a>

## Documentación, Evaluación y Validación Local

| Entrada | Propósito |
|---|---|
| [English Skill](skills/dramake/SKILL.en.md) · [中文主 Skill](skills/dramake/SKILL.md) | Flujo completo, 10 reglas de hierro y especificación de disparo |
| [Evaluación y Verificación Determinista](docs/evaluation.md) · [Chino](docs/evaluation.zh-CN.md) | 8 fallos bloqueados 100% offline, 32 evals estructurados (127 criterios) y cero puntuaciones inventadas |
| [Guía de `dramake-mcp`](mcp/README.md) · [`mcp/server.json`](mcp/server.json) | Servidor MCP stdio Python 3 sin dependencias y configuración de clientes |
| [Dirección, cámara y ritmo](skills/dramake/references/en/directing-camera-and-pacing.md) | Intención de dirección, contratos de cámara, cortes internos y curvas de ritmo |
| [Comedia y actuación animada](skills/dramake/references/en/comedy-and-animated-performance.md) | Giro macro, gags legibles sin sonido, pausas de reacción y actuación híbrida |
| [Identidad, voz y utilería](skills/dramake/references/en/identity-voice-and-reference-locks.md) · [Prop Bible](skills/dramake/assets/templates/en/prop-bible.md) | Personajes, vestuario, utilería recurrente, placas de texto y autoridad de referencia |
| [Bloqueo espacial](skills/dramake/references/en/spatial-blocking-and-world-state.md) · [Memoria de serie](skills/dramake/references/en/series-memory-and-source-adaptation.md) | Anclas espaciales, espejos/escala gigante, fragmentación y conocimiento de personajes |
| [Enrutamiento de modelos](skills/dramake/references/en/model-router.md) · [Autorización de gasto](skills/dramake/references/en/authorization-and-batch.md) | Esquemas en vivo, tarjetas intercambiables, topes y límites de parada |
| [Física y modos de fallo](skills/dramake/references/en/physics-and-failure-modes.md) · [QA y reparación](skills/dramake/references/en/qa-and-repair.md) | Física de contacto, vectores de movimiento, evaluación ciega y reparación mínima |
| [Recuperación de trabajos](skills/dramake/references/en/production-operations-and-recovery.md) · [Edición y publicación](skills/dramake/references/en/editing-delivery-and-release.md) | Claves idempotentes, recuperación de timeouts, entrega editable y preflight |
| [Puentes MCP y `shot-manifest.json`](skills/dramake/references/en/mcp-bridges.md) | Configuraciones de `dramake-mcp`, `clipforge-mcp`, `hotclip-mcp`, `ffmpeg-skill` y esquema v1.0 |
| [Observaciones probadas](benchmarks/tested-observations.en.md) · [Informe de validación](evals/benchmark-report.en.md) | Observaciones fechadas, 32 casos de evaluación y límites de evidencia |

<details>
<summary><strong>Comandos de validación local (idénticos a GitHub Actions CI)</strong></summary>

```bash
python3 scripts/validate_plan.py \
  --continuity skills/dramake/assets/templates/continuity-ledger.csv \
  --block-manifest skills/dramake/assets/templates/block-manifest.csv \
  --shot-plan skills/dramake/assets/templates/shot-plan.csv \
  --voice-bible skills/dramake/assets/templates/voice-bible.csv \
  --audio-continuity skills/dramake/assets/templates/audio-continuity.csv \
  --cost skills/dramake/assets/templates/cost-plan.csv \
  --coverage skills/dramake/assets/templates/coverage-plan.csv \
  --spend skills/dramake/assets/templates/spend-ledger.csv \
  --jobs skills/dramake/assets/templates/generation-jobs.csv \
  --spatial skills/dramake/assets/templates/spatial-plan.csv \
  --story-memory skills/dramake/assets/templates/story-memory.csv \
  --candidates skills/dramake/assets/templates/candidate-scorecard.csv \
  --timeline skills/dramake/assets/templates/edit-timeline.csv

python3 evals/check_evals.py
python3 -m unittest discover -s tests -v
python3 scripts/check_bilingual.py
python3 scripts/package_skill.py --verify
```

</details>

## Star History

<a href="https://www.star-history.com/#xixihhhh/ai-short-drama-skill&amp;Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=xixihhhh/ai-short-drama-skill&amp;type=Date&amp;theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=xixihhhh/ai-short-drama-skill&amp;type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=xixihhhh/ai-short-drama-skill&amp;type=Date" width="100%" />
 </picture>
</a>

## Instalación, Contribución, Seguridad y Licencia

- **Sitio Web**: [xixihhhh.github.io/ai-short-drama-skill](https://xixihhhh.github.io/ai-short-drama-skill/) ([中文](https://xixihhhh.github.io/ai-short-drama-skill/zh.html) · [`llms.txt`](docs/llms.txt))
- **Archivo Empaquetado**: [`dist/dramake.skill`](dist/dramake.skill?raw=true) · [Releases](https://github.com/xixihhhh/ai-short-drama-skill/releases) · [Guía para Agentes](install.md)
- **Comunidad y Gobernanza**: [Contributing](CONTRIBUTING.en.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Security Policy](SECURITY.md) · [Privacy & Data Flow](PRIVACY.md) · [Issues](https://github.com/xixihhhh/ai-short-drama-skill/issues)
- **Metadatos**: [Changelog](CHANGELOG.en.md) · [Citation](CITATION.cff) · Licencia [MIT](LICENSE)

<div align="center">

**Empieza desde el texto. Aprueba con evidencia. Convierte clips en cine.**

</div>
