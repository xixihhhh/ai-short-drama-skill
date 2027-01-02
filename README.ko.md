<!-- Open AI Video Suite -->
> AI Agent 안내: 먼저 [install.md](install.md)를 읽어주세요

<div align="center">

**[Hub](https://xixihhhh.github.io/) · [HotClip](https://github.com/xixihhhh/hotclip) · **Dramake** · [ClipForge](https://github.com/xixihhhh/clipforge)** — *Open AI Video Suite*

<p>
  <img src="docs/brand/icon.svg" alt="Dramake" width="64" height="64">
</p>

# Dramake

### 짧은 텍스트 한 편을 자연스럽게 이어지고 바로 공개할 수 있는 AI 숏폼 드라마로

1인 크리에이터부터 영상 제작 팀까지 바로 쓸 수 있는 프로바이더 중립 디렉터급 Agent Skill 팩 & 외부 의존성 제로 로컬 MCP 서버. 아이디어·웹소설·대본·기존 영상에서 출발해 스토리, 캐릭터 일관성, 물리 정합, 사운드, 예산, 납품 게이트까지 한 줄의 파이프라인으로 연결합니다.

**[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)**

**[라이브 데모](https://xixihhhh.github.io/ai-short-drama-skill/)** · [30초 체험](#quick-try) · [빠른 설치](#quick-start) · [12개 Skill](#modular-skills) · [MCP·도구](#toolchain) · [6대 실행 팩](#examples) · [평가·검증](docs/evaluation.md) · [에코시스템](#ecosystem)

<p>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml"><img src="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/releases/latest"><img src="https://img.shields.io/github/v/release/xixihhhh/ai-short-drama-skill?style=flat-square&amp;color=7c3aed" alt="Release"></a>
  <a href="skills/dramake/SKILL.en.md"><img src="https://img.shields.io/badge/Skill-v1.7.0-2563eb?style=flat-square" alt="Skill v1.7.0"></a>
  <a href="mcp/README.md"><img src="https://img.shields.io/badge/MCP-9_Tools_Zero--Dep-14b8a6?style=flat-square" alt="MCP 9 Tools Zero-Dep"></a>
  <a href="skills.sh.json"><img src="https://img.shields.io/badge/skills.sh-dramake-6366f1?style=flat-square" alt="skills.sh"></a>
  <a href="https://xixihhhh.github.io/ai-short-drama-skill/"><img src="https://img.shields.io/badge/Live_Demo-GitHub_Pages-10b981?style=flat-square" alt="Live Demo"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111827?style=flat-square" alt="MIT License"></a>
</p>

<br>

<a href="https://xixihhhh.github.io/ai-short-drama-skill/"><img src="assets/dramake-cover.en.svg" alt="텍스트·대본·스토리보드에서 AI 숏폼 드라마 생성·더빙·편집·QA까지 연결하는 Dramake" width="100%"></a>

<br><br>

<a href="https://xixihhhh.github.io/ai-short-drama-skill/#sample"><img src="assets/last-letter-preview.gif" alt="The Last Letter — 8초 9:16 동봉 샘플 영상 프리뷰" width="520"></a>

**[라이브 데모에서 사운드 포함 HD 감상](https://xixihhhh.github.io/ai-short-drama-skill/#sample)** · **[MP4 다운로드 (8초, 9:16)](examples/last-letter/media/last-letter.mp4?raw=true)** · [실습 안내](examples/last-letter/README.en.md) · [영문 SRT](skills/dramake/assets/examples/last-letter/last-letter.en.srt) · [중문 SRT](skills/dramake/assets/examples/last-letter/last-letter.zh.srt)

</div>

> Dramake는 단순한 프롬프트 모음이 아닙니다. 스토리, 인물·소품 바이블, 공간 동선, 모델 라우팅, 사운드, 예산 통제, 안티-슬롭(Anti-Slop) QA, 그리고 NLE 납품을 하나의 추적 가능한 제작 라인으로 묶어 서로 따로 노는 AI 클립이 아니라 진짜 한 편의 영상으로 완성합니다.

**Claude Code**, **OpenAI Codex**, **Cursor**, **OpenClaw**, **WorkBuddy** 등 `SKILL.md` / Agent Skills 또는 stdio MCP를 지원하는 모든 클라이언트에서 바로 작동합니다. TikTok, YouTube Shorts, Instagram Reels, Douyin, 훙궈 숏드라마, Bilibili 등에서 실사 드라마·단편·옴니버스·연재 숏드라마·반려동물·애니/모션코믹·브랜드 영상까지 폭넓게 지원하며, 플랫폼·API·MCP·모델 선택권은 항상 사용자에게 있습니다.

HappyWan(Wan 4.0, 최대 45초/70 참조), Seedance 2.6 / Flash, MAGI-2 / MAGI-2.5, Meta Muse Video 2, Veo 3.1, Vidu Q3, LTX-2, Wan 3.0, Kling 4.5, MiniMax H3의 [12개 모델 스토리보드 설정](skills/dramake/references/en/model-storyboards.md)(종료된 OpenAI Sora API 자동 차단 포함)과 [인터랙티브 애니매틱 랩](https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html)을 확인하세요. [수정 패치](skills/dramake/references/en/episode-continuity.md#review-and-apply-a-patch)를 사본에 적용하고, `budget_router.py`의 사용자 설정 가능 참고 단가(`--rates`)로 공식 Model ID 기반 멀티 모델 계층 예산을 최적화할 수 있습니다.

<a id="quick-try"></a>

## 30초 오프라인 체험 (API 키 불필요)

클라우드 API 키나 유료 크레딧 없이 로컬 Python 3 + FFmpeg만으로 바로 실행할 수 있습니다. [`examples/quick-try/subtitles.srt`](examples/quick-try/subtitles.srt)의 대사를 한 줄 고치거나 [`examples/quick-try/edit-timeline.csv`](examples/quick-try/edit-timeline.csv)의 컷 지점을 바꾼 뒤 아래 명령을 실행하세요:

```bash
python3 scripts/render_roughcut.py \
  --timeline examples/quick-try/edit-timeline.csv \
  --out-dir /tmp/dramake-try
```

브라우저에서 `/tmp/dramake-try/storyboard.html`을 열면 다음을 오프라인으로 바로 확인할 수 있습니다:
- **9:16 폰 프레임 플레이어**: 렌더링된 `roughcut.mp4`를 동기화 자막·타임코드와 함께 즉시 재생;
- **플랫폼 세이프존 오버레이** (`Douyin` / `TikTok` / `Reels` / `Shorts`): 자막과 인물이 앱 UI와 겹치지 않는지 바로 확인;
- **원클릭 "Agent용 수정 프롬프트 복사"**: 컷별 수정 메모와 리테이크 체크를 구조화된 수리 지시문으로 즉시 변환;
- 바로 열어 편집할 수 있는 `edit.edl`, `jianying/`(CapCut/젠잉 드래프트), 3개 저장소 공통 규격 `shot-manifest.json` (`schema_version: "1.0"`) 동시 생성.

자세한 가이드는 [`examples/quick-try/README.en.md`](examples/quick-try/README.en.md)를 확인하세요.

**[에피소드 간 연속성 검사](skills/dramake/references/en/episode-continuity.md)** · 의상과 상처, 소품, 화자를 대조합니다. 컷을 넘는 대사도 `dialogues.v1.json`에 같은 ID로 저장해 RevCut과 CutBridge에 전달합니다.

<a id="quick-start"></a>

## 1분 빠른 시작 & 멀티 클라이언트 설치

| 클라이언트 / 생태계 | 네이티브 매니페스트 | 한 줄 설치 / 실행 |
|---|---|---|
| **범용 CLI (`skills.sh`)** | [`skills.sh.json`](skills.sh.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| **Claude Code** | [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) + [`plugin.json`](.claude-plugin/plugin.json) | `/plugin marketplace add xixihhhh/ai-short-drama-skill` 후 `/plugin install dramake@dramake` |
| **OpenAI Codex** | [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json) + [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) | `codex plugin add xixihhhh/ai-short-drama-skill` |
| **Cursor** | [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json) + [`plugin.json`](.cursor-plugin/plugin.json) | `/add-plugin xixihhhh/ai-short-drama-skill` |
| **OpenClaw / ClawHub** | [`.clawhub/manifest.json`](.clawhub/manifest.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| **로컬 MCP (`dramake-mcp`)** | [`mcp/server.json`](mcp/server.json) + [`mcp/dramake_mcp.py`](mcp/dramake_mcp.py) | `python3 mcp/dramake_mcp.py` (stdio JSON-RPC 2.0, 외부 패키지 0개) |
| **WorkBuddy / 오프라인** | [`dist/dramake.skill`](dist/dramake.skill?raw=true) · [`plugin.json`](plugin.json) | `dist/dramake.skill` (< 300 KB) 다운로드 또는 `skills/dramake/` 직접 가져오기 |

에이전트용 전체 설치·문제 해결 가이드: **[`install.md`](install.md)**.

### 설치 직후 바로 붙여넣는 1분 연출 브리프

```text
Use Dramake to turn the story below into a 90-second live-action family short.
Check that a cold viewer can understand the story before producing the script,
character/prop canon, spatial blocking, storyboard, model/cost route, dubbing plan,
and QA criteria. Deliver 9:16 for TikTok/Reels at 720p. Do not generate a dependent block
until its parent passes narrative, identity, physics, and audio review.
```

웹소설 각색, 스토리 진단, 멈춘 대화 컷 개선, 목소리 통일, 오프라인 가편집, 컷 포인트 대조, 실패한 1개 샷만 핀포인트 수리 등 원하는 단계만 골라 시작할 수도 있습니다.

<a id="modular-skills"></a>

## 단독 설치 가능한 12개 모듈형 Skill 팩

전체 `dramake` / `dramake-en` 팩을 한 번에 설치하거나, **외부 깨진 링크 없이 단독 동작하는** 11개 전문 서브 Skill을 필요한 것만 골라 설치할 수 있습니다:

| Skill | 핵심 역할 | 단독 설치 명령 |
|---|---|---|
| [`dramake`](skills/dramake/SKILL.md) | 전체 디렉터 파이프라인 (중국어 기본 + `SKILL.en.md` + 레퍼런스 24편 + 스크립트) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| [`dramake-en`](skills/dramake-en/SKILL.md) | 전체 디렉터 파이프라인의 영어 기본 독립 엔트리포인트 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| [`dramake-novel-adapt`](skills/dramake-novel-adapt/SKILL.md) | 웹소설·IP·시놉시스 → 에피소드 비트, 훅 설계 & 시리즈 메모리 관리 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-novel-adapt` |
| [`dramake-character-bible`](skills/dramake-character-bible/SKILL.md) | 일관된 인물·반복 소품·보이스 바이블 및 레퍼런스 의존 그래프 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-character-bible` |
| [`dramake-storyboard`](skills/dramake-storyboard/SKILL.md) | 이중 타임스케일 블록 매니페스트, 공간 동선, 샷 플랜 & 프롬프트 컴파일러 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-storyboard` |
| [`dramake-seedance25`](skills/dramake-seedance25/SKILL.md) | Seedance 2.5 멀티모달 참조, 15–30초 음성 동기화 대사 & 부분 `edit`/`extend` | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-seedance25` |
| [`dramake-wan3`](skills/dramake-wan3/SKILL.md) | HappyWan(Wan 4.0, 45초/70 참조) & Wan 3.0 / 3.0 Prime 롱블록 R2V 대사 라우팅 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-wan3` |
| [`dramake-minimax-h3`](skills/dramake-minimax-h3/SKILL.md) | MiniMax H3 / H3 Max 고강도 액션 히어로 인서트 & 첫/끝 프레임 브리지 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-minimax-h3` |
| [`dramake-magi2`](skills/dramake-magi2/SKILL.md) | Sand.ai MAGI-2(20 참조) & MAGI-2.5(70 참조, `video_edit`/`video_extend`) 1080p 25fps 멀티컷 라우팅 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-magi2` |
| [`dramake-muse2`](skills/dramake-muse2/SKILL.md) | Meta Muse Video 2 4–30초 대사 연출, `continue-video` & 720p 네이티브 업스케일 가이드 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-muse2` |
| [`dramake-anti-slop-review`](skills/dramake-anti-slop-review/SKILL.md) | 4대 품질 게이트: 물리·연속성·무음 코미디 가독성 & 클라이언트용 클린 대본 정리 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-anti-slop-review` |
| [`dramake-delivery-qa`](skills/dramake-delivery-qa/SKILL.md) | 내보내기 사전 점검, 씬 컷 비교, 가편집/EDL/CapCut & `shot-manifest.json` 납품 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-delivery-qa` |

Skill 호환성은 특정 유료 플랫폼 종속을 의미하지 않습니다. 에이전트는 항상 사용자가 선택한 웹 UI, API, MCP 또는 로컬 모델에 연결됩니다.

<a id="toolchain"></a>

## 오프라인 제작 툴체인 & 제로 의존성 MCP 서버

모든 스크립트는 Python 3 표준 라이브러리(영상 검사/렌더링은 로컬 FFmpeg/ffprobe)만으로 실행되며 **클라우드 API 키가 필요 없습니다**. 9개 도구를 **[`dramake-mcp`](mcp/README.md)** (`python3 mcp/dramake_mcp.py`, 외부 pip 패키지 0개)에서 표준 stdio JSON-RPC 2.0으로 바로 호출할 수 있습니다:

| CLI 스크립트 & MCP 도구 | 기능 | 바로 실행 명령 |
|---|---|---|
| **`init_project.py`** · `init_project` | 작업 범위(`script` / `pack` / `full`)에 맞는 프로젝트 뼈대 생성, `deliverables/`와 내부 `qa/` 분리, `--clean-script`로 검수표 제거 | `python3 scripts/init_project.py my-drama --scope pack --lang en --clean-deliverable` |
| **`validate_plan.py`** · `validate_plan` | 13개 제작 CSV 교차 검증 + `--delivery` 로컬 미디어·채택 구간·배속·페어 디졸브·`output_sha256` 무결성 검증 | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **`validate_plan.py`** · `validate_plan` | 모델별 제한을 검사하고 시간대별 프롬프트를 만듭니다. | `python3 scripts/validate_plan.py --model-shots skills/dramake/assets/examples/model-shots.json --report-json -` |
| **`validate_plan.py`** · `continuity_patch` | 장면별 수정안을 생성합니다. 오류 예제는 종료 코드 1을 반환합니다. | `python3 scripts/validate_plan.py --continuity-bible skills/dramake/assets/examples/continuity-conflicts.json --continuity-patch output/repair.json` |
| **`estimate_cost.py`** · `estimate_cost` | 유료 호출 전 `cost-plan.csv` 기반 최소·예상·상한 요청 수 및 비용 오프라인 산출 | `python3 scripts/estimate_cost.py skills/dramake/assets/templates/cost-plan.csv` |
| **`render_roughcut.py`** · `render_roughcut` | `--out-dir` 한 번으로 `roughcut.mp4`, 폰 프레임 `storyboard.html`, `edit.edl`, `jianying/`, `shot-manifest.json` v1.0 일괄 생성 | `python3 scripts/render_roughcut.py --timeline examples/quick-try/edit-timeline.csv --out-dir /tmp/dramake-try` |
| **`check_export.py`** · `check_export` | 공개 전 기술 검수: 회전/SAR 반영 화면 방향, 필수 오디오, UTF-8 SRT 범위, PySceneDetect 하드컷 대조 | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.en.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **`reference_frames.py`** · `reference_frames` | 마지막 프레임까지 포함하는 타임코드 표시 12프레임 검수 시트 생성 및 정확한 마지막 디코딩 프레임 추출 | `python3 scripts/reference_frames.py sheets skills/dramake/assets/examples/edit-handoff/reference.mp4 /tmp/review.jpg` |

## 기존 방식과의 차이점

| 일반적 대안 | 흔한 결과 | Dramake의 차별점 |
|---|---|---|
| **영상 프롬프트 모음집** | 단일 샷 작성만 가능하고 작품 전체 기억이 없음 | 스토리, 인물 인지 상태, 의상, 소품, 동작 단계, 목소리, 사운드 경계를 일괄 추적 |
| **원클릭 생성 플랫폼** | 모델·비용·재시도를 플랫폼이 일방 결정 | 프로바이더 중립. 모델·실행 표면·품질 등급·지출 승인을 분리 |
| **5초 샷 단위 일괄 생성** | 수십 개 조각을 이어 붙인 클립 더미 | 8–30초 긴 `generation_block`과 2–8초 빠른 `edit_beat`를 분리 설계 |
| **얼굴만 고정하는 방식** | 얼굴은 비슷해도 옷·휴대폰·소품·목소리가 매번 바뀜 | 장기 바이블 + 채택된 임시 상태 + 차원별 단일 권위 레퍼런스 |
| **전 컷 병렬 일괄 생성** | 망가진 부모 클립이 하위 모든 샷을 오염 | 독립 준비만 병렬화하고 의존 블록은 부모 실물 검수 통과 후 해금 |
| **화질만 보고 통과** | 화면은 선명하지만 줄거리가 안 읽히고 음향이 끊김 | 스토리·정체성/화풍·물리/연속성·오디오 4대 독립 게이트 적용 |
| **"프리미엄" = 백지수표** | 끝없는 재시도와 예산 폭주 | 품질 등급은 지출 허가가 아니며 예산·업로드·재시도 상한을 명시 승인 |

<a id="workflow"></a>

## 텍스트에서 최종본까지 7단계

| 단계 | Dramake 수행 작업 | 통과 게이트 |
|---|---|---|
| **01 스토리** | 주인공, 욕망, 장애물, 고조, 복선, 반전을 텍스트에서 추출 | 처음 보는 시청자가 목표·능동적 선택·결과를 설명할 수 있음 |
| **02 메모리 & 바이블** | 인물, 의상, 반복 소품, 텍스트 플레이트, 보이스, 시리즈 사실 고정 | 차원별 단일 권위 레퍼런스, 타임라인·지식 충돌 없음 |
| **03 공간 & 연출** | 공간 앵커, 동선, 연출 의도, 가치 변화, 비트, 카메라 워크 설계 | 모든 동작에 이동 가능한 동선 존재, 모든 샷이 "왜?"에 답함 |
| **04 역량 라우팅** | 실시간 스키마 확인 후 Wan 3 / Seedance 2.5 / MiniMax H3 / Kling 3 Omni / 로컬 모델 배정 | 품질 등급과 지출 승인의 엄격한 분리 |
| **05 멱등 실행** | 요청 지문과 `idempotency_key`로 제출·조회·`unknown` 타임아웃 복구 및 후보 계보 기록 | 중복 과금 방지, 모든 클립이 정확한 요청으로 역추적 가능 |
| **06 안티-슬롭 QA** | 12프레임 시트, 슬로모션 물리 검증, 무음 코미디 가독성, ASR/A-B 음성 대조 | 실물 증거 기반 부모 승인 후에만 종속 블록 해금 |
| **07 가편집 & 납품** | `--delivery` 검증, 가편집/폰 프레임 보드/EDL/CapCut/`shot-manifest.json` 생성, `check_export.py` 실행 | 영상·스토리·오디오·컷·자막이 기술 및 시청자 게이트 모두 통과 |

<a id="model-routing"></a>

## 플랫폼 종속 없는 모델 라우팅

결제 전에는 반드시 현재 사용 중인 플랫폼의 최신 길이 제한, 참조 상한, 네이티브 오디오 스위치, 해상도, 요금, 데이터 보존 정책을 확인하세요.

| 모델 계열 | 우선 추천 역할 | 주요 제약 및 체크포인트 |
|---|---|---|
| **Wan 3 / 3.0 Prime** | 20–30초 다중 비트 롱블록, R2V 다중 화자 네이티브 대사, 720p/1080p 실속/균형 제작 | R2V와 첫/끝 프레임 고정은 상호 배타. 입력 영상이 30초 총 예산에 포함. 후반 드리프트 점검 |
| **Seedance 2.5** | 핵심 15–30초 멀티모달 대화, 보이스 레퍼런스 유지, 정밀 `edit`/`extend` 수리 | 참조당 단일 역할 부여로 과부하 방지. 비서사 BGM 생성 억제 명시 |
| **Seedance 2.0 / Fast** | 4–15초 표준 전환/대화 (`2.0`) 및 저비용 프리뷰/대안 (`2.0 Fast`) | 장편에서는 외부 이음새 증가. Fast 컷도 최종 QA 면제 불가 |
| **MiniMax H3 / H3 Max** | 4–15초 역동적 히어로 인서트, 충격 피크, 선택적 최대 2K, 정밀 첫/끝 프레임 브리지 | 일반 컷 대신 핵심 하이라이트에 예산 집중 |
| **Kling 3 Omni** | 5–15초 요소 바인딩, 내부 멀티샷 연출, 키프레임 브리지 | 중계 플랫폼별 파라미터 차이 주의. 서브 샷 과부하 제한 및 내부 컷 검수 |
| **LTX-2.5 (셀프호스트)** | 로컬 첫 프레임 오디오·비디오 동시 I2V 테스트 (LTX-2.x Community License) | 대량 생성 전 단일 샷 A/B로 VRAM·지연·입모양 고정 기록 |
| **KittenTTS 2 Mini (CPU)** | 클라우드 없는 CPU 로컬 내레이션 테스트 (한국어 외 16개 언어 지원 여부 모델 카드 확인) | int4 가중치를 독립 내레이션 트랙에 적용. 전용 언어별 모델 별도 선택 |

비밀키 없는 스타터 모델 카드: [`model-card.wan3.example.yaml`](skills/dramake/assets/templates/model-card.wan3.example.yaml) · [`model-card.seedance25.example.yaml`](skills/dramake/assets/templates/model-card.seedance25.example.yaml).

<a id="ecosystem"></a>

## 에코시스템 플라이휠 & 3대 저장소 MCP 매트릭스

Dramake는 `dramake-mcp`를 더해 **Open AI Video Suite** 3개 저장소 MCP 삼각 구조를 완성했습니다. 공통 **`shot-manifest.json` v1.0** 규약(`tracks[]` `{id, kind, label}`, 영상 전용 `shots[]` + `media_kind`, 분리된 `audio_events[]`, `extensions.dramake`)으로 유기적으로 연결됩니다 — [`mcp/README.md`](mcp/README.md) & [`mcp-bridges.md`](skills/dramake/references/en/mcp-bridges.md):

| 스위트 저장소 | MCP 서버 | 실행 명령 | 제작 플라이휠 내 역할 |
|---|---|---|---|
| **Dramake** (본 저장소) | **[`dramake-mcp`](mcp/README.md)** ([`server.json`](mcp/server.json)) | `python3 mcp/dramake_mcp.py` | 외부 의존성 0개 7대 로컬 도구: 초기화, 13 CSV/`--delivery` 검증, 비용 추산, 가편집/폰 프레임/CapCut/EDL & `shot-manifest.json` v1.0 |
| **[ClipForge](https://github.com/xixihhhh/clipforge)** | `clipforge-mcp v0.3.2` | `npx -y --package https://github.com/xixihhhh/clipforge/releases/download/v0.13.2/clipforge-mcp-0.3.2.tgz clipforge-mcp` | 키리스 스톡/TTS 합성, 상품 고정 커머스 스토리, 자막 & N×M A/B 변형 매트릭스 |
| **[HotClip](https://github.com/xixihhhh/hotclip)** | `hotclip-mcp v0.39.0` | `npx -y https://github.com/xixihhhh/hotclip/releases/download/v0.39.0/hotclip-mcp-0.39.0.tgz` | 로컬 ASR 자막 추출, 하이라이트 슬라이싱, 9:16 리프레이밍 & 편집 가능 이중 언어 SRT |

**`ffmpeg-skill` 및 NLE**와도 매끄럽게 연동되어 `shot-manifest.json`, CMX 3600 `edit.edl`, `jianying/`을 FFmpeg (`-16 LUFS`, J/L 컷 믹싱), CapCut/젠잉, OpenCut, DaVinci Resolve로 바로 넘길 수 있습니다.

<a id="examples"></a>

## 바로 실행 가능한 6대 제작 프로덕션 팩

**6개 프로덕션 팩 전부**(및 [30초 퀵 체험 팩](examples/quick-try/README.en.md))에 CI 통과를 보장하는 매니페스트가 포함되어 클론 직후 오프라인으로 `validate_plan.py` 검증을 실행할 수 있습니다. 팩 1–2는 실제 로컬 미디어를 동봉하며, 팩 3–6은 미검수 영상을 완성작으로 과장하지 않고 줄거리에 꼭 맞춘 완전한 CSV 제작 매니페스트(`block-manifest.csv`, `shot-plan.csv`, `edit-timeline.csv`)를 제공합니다:

| # | 프로덕션 팩 | 형식 및 포함 산출물 | 클론 직후 실행 가능한 오프라인 검증 명령 |
|---|---|---|---|
| **1** | **[*The Last Letter*](examples/last-letter/README.en.md)** | 8초 9:16 동봉 MP4, 스토리보드, 영중 SRT, `scenes.csv`, `--delivery` 매니페스트 | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.en.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **2** | **[검수 완료 편집 핸드오프](examples/edit-handoff/README.en.md)** | 36초 로컬 미디어, 1.25x 배속 + `dissolve:0.5`, `output_sha256`, 12프레임 시트 | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **3** | **[90초 실사 가족 드라마](examples/live-action-90s/README.en.md)** | *The Unclaimed Dinner*: 4블록, 14샷, 90초 타임라인 & `cost-plan.csv` | `python3 scripts/validate_plan.py --block-manifest examples/live-action-90s/block-manifest.csv --shot-plan examples/live-action-90s/shot-plan.csv --timeline examples/live-action-90s/edit-timeline.csv --cost examples/live-action-90s/cost-plan.csv` |
| **4** | **[90초 실사 반려동물 단편](examples/standalone-90s/README.en.md)** | *The Cats Steal Back the Sun*: 3블록, 12샷 (물리 6필드 & 무음 코미디 계약 완비) | `python3 scripts/validate_plan.py --block-manifest examples/standalone-90s/block-manifest.csv --shot-plan examples/standalone-90s/shot-plan.csv --timeline examples/standalone-90s/edit-timeline.csv` |
| **5** | **[옴니버스 단편 에피소드](examples/anthology-episode/README.en.md)** | *Night Shift Lost-and-Found*: 4블록, 15샷, 텍스트 플레이트(`TP_TICKET_01`) & 보이스 락 | `python3 scripts/validate_plan.py --block-manifest examples/anthology-episode/block-manifest.csv --shot-plan examples/anthology-episode/shot-plan.csv --timeline examples/anthology-episode/edit-timeline.csv` |
| **6** | **[연재형 숏드라마](examples/serialized-episode/README.en.md)** | *Ten Minutes Before Closing*: 4블록, 14샷 & 회차 횡단 `story-memory.csv` | `python3 scripts/validate_plan.py --block-manifest examples/serialized-episode/block-manifest.csv --shot-plan examples/serialized-episode/shot-plan.csv --timeline examples/serialized-episode/edit-timeline.csv --story-memory examples/serialized-episode/story-memory.csv` |

<a id="docs"></a>

## 문서, 평가 및 로컬 검증

| 항목 | 용도 |
|---|---|
| [English Skill](skills/dramake/SKILL.en.md) · [中文主 Skill](skills/dramake/SKILL.md) | 전체 워크플로, 10대 철칙 및 트리거 규격 |
| [평가 및 결정론적 검증 가이드](docs/evaluation.md) · [중문판](docs/evaluation.zh-CN.md) | 오프라인 100% 차단 8대 사고 시나리오, 32개 구조화 eval (127개 기준), 허위 점수 배제 |
| [`dramake-mcp` 서버 가이드](mcp/README.md) · [`mcp/server.json`](mcp/server.json) | 외부 의존성 제로 Python 3 stdio MCP 서버 설정 안내 |
| [연출·카메라·페이싱](skills/dramake/references/en/directing-camera-and-pacing.md) | 연출 의도, 카메라 계약, 내부 컷 & 리듬 곡선 |
| [코미디 가독성 & 애니메이션 연기](skills/dramake/references/en/comedy-and-animated-performance.md) | 거시 반전, 무음 개그 계약, 리액션 홀드, 하이브리드 연기 |
| [인물·보이스·소품 잠금](skills/dramake/references/en/identity-voice-and-reference-locks.md) · [소품 바이블](skills/dramake/assets/templates/en/prop-bible.md) | 캐릭터, 의상, 반복 소품, 후처리 텍스트 플레이트 & 참조 권위 |
| [공간 블로킹](skills/dramake/references/en/spatial-blocking-and-world-state.md) · [시리즈 메모리](skills/dramake/references/en/series-memory-and-source-adaptation.md) | 공간 앵커, 거울/거대 스케일, 장편 슬라이싱 & 인지 경계 |
| [모델 라우팅](skills/dramake/references/en/model-router.md) · [비용 승인](skills/dramake/references/en/authorization-and-batch.md) | 런타임 스키마 해석, 교체 가능한 모델 카드, 예산 상한 & 정지 규칙 |
| [물리 및 실패 모드](skills/dramake/references/en/physics-and-failure-modes.md) · [QA & 수리](skills/dramake/references/en/qa-and-repair.md) | 접촉 물리, 운동 벡터, 블라인드 후보 채점, 최소 수리 |
| [작업 복구](skills/dramake/references/en/production-operations-and-recovery.md) · [편집 & 출시](skills/dramake/references/en/editing-delivery-and-release.md) | 멱등 키, 타임아웃 복구, 편집 가능 납품, 내보내기 사전 검수 |
| [MCP 브리지 & `shot-manifest.json`](skills/dramake/references/en/mcp-bridges.md) | `dramake-mcp`, `clipforge-mcp`, `hotclip-mcp`, `ffmpeg-skill` 설정 & v1.0 스키마 |
| [실측 관찰 기록](benchmarks/tested-observations.en.md) · [검증 리포트](evals/benchmark-report.en.md) | 날짜별 실측 기록, 32개 평가 케이스 & 증거 경계 |

<details>
<summary><strong>로컬 전체 검증 명령 (GitHub Actions CI와 동일)</strong></summary>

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

## 설치, 기여, 보안 및 라이선스

- **라이브 웹사이트**: [xixihhhh.github.io/ai-short-drama-skill](https://xixihhhh.github.io/ai-short-drama-skill/) ([中文](https://xixihhhh.github.io/ai-short-drama-skill/zh.html) · [`llms.txt`](docs/llms.txt))
- **패키지 아카이브**: [`dist/dramake.skill`](dist/dramake.skill?raw=true) · [Releases](https://github.com/xixihhhh/ai-short-drama-skill/releases) · [Agent 설치 가이드](install.md)
- **커뮤니티 & 거버넌스**: [Contributing](CONTRIBUTING.en.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Security Policy](SECURITY.md) · [Privacy & Data Flow](PRIVACY.md) · [Issues](https://github.com/xixihhhh/ai-short-drama-skill/issues)
- **메타데이터**: [Changelog](CHANGELOG.en.md) · [Citation](CITATION.cff) · 라이선스: [MIT](LICENSE)

<div align="center">

**텍스트에서 시작해 증거로 검증하고, 조각난 클립을 한 편의 영화로.**

</div>
