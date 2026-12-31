<!-- Open AI Video Suite -->
> AI Agent 向けガイド：最初に [install.md](install.md) を参照してください

<div align="center">

**[Hub](https://xixihhhh.github.io/) · [HotClip](https://github.com/xixihhhh/hotclip) · **Dramake** · [ClipForge](https://github.com/xixihhhh/clipforge)** — *Open AI Video Suite*

<p>
  <img src="docs/brand/icon.svg" alt="Dramake" width="64" height="64">
</p>

# Dramake

### 一つのテキストから、物語が通じ、繋がり、公開できる AI ショートドラマへ

個人クリエイターから映像制作チームまで使える、プロバイダー中立・ディレクター品質の Agent Skill パック ＆ 外部依存ゼロのローカル MCP サーバー。アイデア、小説、脚本、あるいは既存素材から出発し、物語・キャラクター一貫性・物理整合・音声・予算・納品の明確なゲートを通して制作ラインを構築します。

**[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)**

**[ライブデモ](https://xixihhhh.github.io/ai-short-drama-skill/)** · [30秒体験](#quick-try) · [導入手順](#quick-start) · [12個のSkill](#modular-skills) · [MCP・ツール群](#toolchain) · [6つの実行パック](#examples) · [評価・検証](docs/evaluation.md) · [エコシステム](#ecosystem)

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

<a href="https://xixihhhh.github.io/ai-short-drama-skill/"><img src="assets/dramake-cover.en.svg" alt="テキスト・脚本・絵コンテから AI ショートドラマの完成・検品までを繋ぐ Dramake" width="100%"></a>

<br><br>

<a href="https://xixihhhh.github.io/ai-short-drama-skill/#sample"><img src="assets/last-letter-preview.gif" alt="The Last Letter — 8秒 9:16 同梱サンプル映像プレビュー" width="520"></a>

**[ライブデモで音声付き HD 再生](https://xixihhhh.github.io/ai-short-drama-skill/#sample)** · **[MP4 ダウンロード（8秒・9:16）](examples/last-letter/media/last-letter.mp4?raw=true)** · [再現ガイド](examples/last-letter/README.en.md) · [英語 SRT](skills/dramake/assets/examples/last-letter/last-letter.en.srt) · [中国語 SRT](skills/dramake/assets/examples/last-letter/last-letter.zh.srt)

</div>

> Dramake は単なるプロンプト集ではありません。物語設計、キャラクター・小道具の正典管理、空間ブロッキング、モデルルーティング、音声、コスト管理、低品質出力を防ぐ QA、そして NLE 納品までを一本の追跡可能な制作ラインに統合し、「バラバラな動画クリップの寄せ集め」ではなく「一本の作品」に仕上げます。

**Claude Code**、**OpenAI Codex**、**Cursor**、**OpenClaw**、**WorkBuddy** など、`SKILL.md` / Agent Skills や stdio MCP に対応したあらゆるクライアントで利用可能。TikTok、YouTube Shorts、Douyin、紅果短劇、Instagram Reels、Bilibili に向け、実写ドラマ・単発ショート・アンソロジー・連続ドラマ・ペット・アニメ／モーションコミック・ブランド動画まで幅広く対応します。利用するプラットフォーム、API、MCP、モデルは常にユーザー自身が選択します。

HappyWan（Wan 4.0・最大 45 秒／70 参照）、Seedance 2.6 / Flash、MAGI-2 / MAGI-2.5、Meta Muse Video 2、Veo 3.1、Vidu Q3、LTX-2、Wan 3.0、Kling 4.5、MiniMax H3 の[12 モデルの絵コンテ設定](skills/dramake/references/en/model-storyboards.md)（提供終了した OpenAI Sora API の自動ブロック付き）や[インタラクティブ・アニマティックラボ](https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html)を確認できます。[修正パッチ](skills/dramake/references/en/episode-continuity.md#review-and-apply-a-patch)はコピーに適用して再検証します。`budget_router.py` による階層モデル予算最適化（設定可能な参考単価、`--rates` で上書き可、公式 Model ID 出力）にも対応しています。

<a id="quick-try"></a>

## 30 秒・API キー不要のオフライン体験

クラウド API キーや有料クレジットは一切不要です。ローカルの Python 3 と FFmpeg だけで動作します。[`examples/quick-try/subtitles.srt`](examples/quick-try/subtitles.srt) のセリフを 1 行書き換えるか、[`examples/quick-try/edit-timeline.csv`](examples/quick-try/edit-timeline.csv) のカット点を調整して、次のコマンドを実行してください：

```bash
python3 scripts/render_roughcut.py \
  --timeline examples/quick-try/edit-timeline.csv \
  --out-dir /tmp/dramake-try
```

ブラウザで `/tmp/dramake-try/storyboard.html` を開くと、以下をその場で確認できます：
- **9:16 スマホ枠オフラインプレイヤー**：書き出した `roughcut.mp4` を同期字幕・タイムコード付きで再生；
- **プラットフォーム別セーフゾーン表示**（`Douyin` / `TikTok` / `Reels` / `Shorts`）：字幕や顔が UI に被らないか即座にチェック；
- **ワンクリック「Agent 向け修正指示コピー」**：カットごとの指摘やリテイク指示を構造化プロンプトとしてコピー；
- そのまま開ける `edit.edl`、`jianying/`（CapCut / 剪映ドラフト）、三リポジトリ共通仕様の `shot-manifest.json`（`schema_version: "1.0"`）を一括出力。

詳しい手順は [`examples/quick-try/README.en.md`](examples/quick-try/README.en.md) をご覧ください。

**[エピソード間の連続性を確認](skills/dramake/references/en/episode-continuity.md)** · 衣装、傷、小道具、話者を照合します。`dialogues.v1.json` ではカットをまたぐ台詞も同じ ID で RevCut と CutBridge に渡せます。

<a id="quick-start"></a>

## 1 分クイックスタート＆マルチクライアント導入

| クライアント / エコシステム | 対応マニフェスト | ワンライン導入 / 起動コマンド |
|---|---|---|
| **汎用 CLI (`skills.sh`)** | [`skills.sh.json`](skills.sh.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| **Claude Code** | [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) + [`plugin.json`](.claude-plugin/plugin.json) | `/plugin marketplace add xixihhhh/ai-short-drama-skill` 実行後 `/plugin install dramake@dramake` |
| **OpenAI Codex** | [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json) + [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) | `codex plugin add xixihhhh/ai-short-drama-skill` |
| **Cursor** | [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json) + [`plugin.json`](.cursor-plugin/plugin.json) | `/add-plugin xixihhhh/ai-short-drama-skill` |
| **OpenClaw / ClawHub** | [`.clawhub/manifest.json`](.clawhub/manifest.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| **ローカル MCP (`dramake-mcp`)** | [`mcp/server.json`](mcp/server.json) + [`mcp/dramake_mcp.py`](mcp/dramake_mcp.py) | `python3 mcp/dramake_mcp.py`（stdio JSON-RPC 2.0・外部パッケージ不要） |
| **WorkBuddy / オフライン** | [`dist/dramake.skill`](dist/dramake.skill?raw=true) · [`plugin.json`](plugin.json) | `dist/dramake.skill`（< 300 KB）をダウンロード、または `skills/dramake/` を直接インポート |

AI Agent 向けの完全な導入・トラブルシューティング手順は **[`install.md`](install.md)** を参照してください。

### そのまま貼って使える 1 分ディレクターブリーフ

```text
Use Dramake to turn the story below into a 90-second live-action family short.
Check that a cold viewer can understand the story before producing the script,
character/prop canon, spatial blocking, storyboard, model/cost route, dubbing plan,
and QA criteria. Deliver 9:16 for TikTok/Douyin at 720p. Do not generate a dependent block
until its parent passes narrative, identity, physics, and audio review.
```

小説の脚色、ストーリー診断、棒立ち会話カットの修正、声質統一、オフライン仮編集、カット点検証、1 ショットだけのピンポイント修復など、任意の工程から部分利用することもできます。

<a id="modular-skills"></a>

## 独立して使える 12 個のモジュラー Skill

フルセットの `dramake` / `dramake-en` はもちろん、**単体完結・リンク切れゼロ**の 11 の専門サブ Skill を必要な分だけ個別導入できます：

| Skill | 担当領域 | 単体インストール |
|---|---|---|
| [`dramake`](skills/dramake/SKILL.md) | フル・ディレクターパイプライン（中国語デフォルト + `SKILL.en.md` + 24 ガイド + スクリプト） | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| [`dramake-en`](skills/dramake-en/SKILL.md) | フルパイプラインの英語デフォルト独立エントリーポイント | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| [`dramake-novel-adapt`](skills/dramake-novel-adapt/SKILL.md) | 小説・Web 小説 IP・あらすじ → 話数ビート、冒頭フック、シリーズ記憶管理 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-novel-adapt` |
| [`dramake-character-bible`](skills/dramake-character-bible/SKILL.md) | キャラクター・頻出小道具・音声バイブルおよび参照資産依存グラフ | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-character-bible` |
| [`dramake-storyboard`](skills/dramake-storyboard/SKILL.md) | 長尺生成ブロック × 短尺編集ビート、空間ブロッキング、ショット計画＆プロンプト設計 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-storyboard` |
| [`dramake-seedance25`](skills/dramake-seedance25/SKILL.md) | Seedance 2.5 マルチモーダル参照、15–30 秒音声同期会話＆局所 `edit`/`extend` | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-seedance25` |
| [`dramake-wan3`](skills/dramake-wan3/SKILL.md) | HappyWan（Wan 4.0・45s/70 参照）＆ Wan 3.0 / 3.0 Prime 長尺ブロック R2V 会話 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-wan3` |
| [`dramake-minimax-h3`](skills/dramake-minimax-h3/SKILL.md) | MiniMax H3 / H3 Max 高アクション重点インサート＆前後フレーム接続 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-minimax-h3` |
| [`dramake-magi2`](skills/dramake-magi2/SKILL.md) | Sand.ai MAGI-2 (482B MoE, 20 参照) & MAGI-2.5 (70 参照, `video_edit`/`video_extend`) 1080p 25fps マルチカット | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-magi2` |
| [`dramake-muse2`](skills/dramake-muse2/SKILL.md) | Meta Muse Video 2 4–30s 対話演出、`continue-video` ＆ 720p ネイティブ超解像ガイド | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-muse2` |
| [`dramake-anti-slop-review`](skills/dramake-anti-slop-review/SKILL.md) | 4 ゲート品質検品：物理整合・連続性・コメディ可読性・納品スクリプト浄化 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-anti-slop-review` |
| [`dramake-delivery-qa`](skills/dramake-delivery-qa/SKILL.md) | 書き出し前技術検査、シーンカット差分、仮編集／EDL／剪映＆ `shot-manifest.json` | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-delivery-qa` |

Skill 互換性は特定の有料サービスへのロックインを意味しません。エージェントは常にユーザーが選んだ Web UI・API・MCP・ローカルモデルに接続します。

<a id="toolchain"></a>

## オフライン制作ツール群＆外部依存ゼロ MCP サーバー

6 本のスクリプトはすべて Python 3 標準ライブラリのみ（動画解析・結合はローカル FFmpeg/ffprobe）で完結し、**クラウド API キー不要**です。さらに **[`dramake-mcp`](mcp/README.md)**（`python3 mcp/dramake_mcp.py`）から標準 stdio JSON-RPC 2.0 ツールとしてそのまま呼び出せます：

| CLI スクリプト & MCP ツール | 役割 | 実行例 |
|---|---|---|
| **`init_project.py`** · `init_project` | 作業規模（`script` / `pack` / `full`）に応じた構成を生成し、`deliverables/` と内部 `qa/` を分離、`--clean-script` で検品表を除去 | `python3 scripts/init_project.py my-drama --scope pack --lang en --clean-deliverable` |
| **`validate_plan.py`** · `validate_plan` | 13 種の制作 CSV を横断検証。`--delivery` でローカル素材、採択区間、速度・ディゾルブ計算、`output_sha256` を厳密チェック | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **`validate_plan.py`** · `validate_plan` | 時間指定のプロンプトを生成して制約を確認。 | `python3 scripts/validate_plan.py --model-shots skills/dramake/assets/examples/model-shots.json --report-json -` |
| **`validate_plan.py`** · `continuity_patch` | 各カットの修正案を出力。矛盾のある例は終了コード 1。 | `python3 scripts/validate_plan.py --continuity-bible skills/dramake/assets/examples/continuity-conflicts.json --continuity-patch output/repair.json` |
| **`estimate_cost.py`** · `estimate_cost` | 有料生成を実行する前に `cost-plan.csv` から最小・想定・上限のリクエスト数と予算をオフライン試算 | `python3 scripts/estimate_cost.py skills/dramake/assets/templates/cost-plan.csv` |
| **`render_roughcut.py`** · `render_roughcut` | `--out-dir` 1 コマンドで `roughcut.mp4`、スマホ枠 `storyboard.html`、`edit.edl`、`jianying/`、`shot-manifest.json` v1.0 を一括生成 | `python3 scripts/render_roughcut.py --timeline examples/quick-try/edit-timeline.csv --out-dir /tmp/dramake-try` |
| **`check_export.py`** · `check_export` | 公開前チェック：回転・SAR を考慮した縦横比、音声トラック有無、UTF-8 SRT 範囲、PySceneDetect のカット点照合 | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.en.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **`reference_frames.py`** · `reference_frames` | 最終フレームまで網羅したタイムコード付き 12 コマ検品シート生成、および正確な最終デコードフレーム抽出 | `python3 scripts/reference_frames.py sheets skills/dramake/assets/examples/edit-handoff/reference.mp4 /tmp/review.jpg` |

## 既存ツールとの違い

| 一般的な代替手法 | よくある結果 | Dramake のアプローチ |
|---|---|---|
| **動画プロンプト集** | 単発カットは作れても作品全体の記憶が抜ける | 物語、人物の認知状態、衣装、小道具、動作位相、声質、音響境界を一貫管理 |
| **ワンクリック生成サイト** | モデル・料金・再試行がプラットフォーム任せ | プロバイダー中立。モデル・実行面・品質レベル・課金承認を分離 |
| **5 秒カットの大量生成** | 継ぎ目だらけのクリップ寄せ集めになる | 8–30 秒の `generation_block` と 2–8 秒の `edit_beat` を二層設計 |
| **顔だけの一貫性維持** | 顔は似ていても服・スマホ・小道具・声が崩れる | 長期正典 + 採択済み一時状態 + 各次元につき単一の権威参照 |
| **全カット同時並列生成** | 親カットの破綻が後続すべてに波及する | 独立した準備のみ並列化し、依存ブロックは親の実物検品後に解禁 |
| **画質だけの確認** | 映像は綺麗でも話が通じず音がちぐはぐ | 物語・一貫性・物理/連続性・音声の 4 独立ゲートで検品 |
| **「高品質指定」＝無制限課金** | リトライ暴走で予算超過 | 品質指定と課金承認を分離し、予算・アップロード・再試行上限を明示承認 |

<a id="workflow"></a>

## テキストから完成版までの 7 ステップ

| ステージ | Dramake の処理内容 | 通過ゲート |
|---|---|---|
| **01 ストーリー設計** | 主人公・欲求・障害・展開・伏線・反転をテキストから構造化 | 初見視聴者（コールドビューワー）が目標・選択・結果を説明できる |
| **02 記憶と正典ロック** | 人物・衣装・反復小道具・文字プレート・声質・話数横断の事実を固定 | 各次元につき参照権威は 1 つ。時系列や知識漏れゼロ |
| **03 空間＆演出設計** | 空間アンカー、動線、演出意図、価値変化、ビートとカメラワークを設計 | すべての移動に到達可能な経路があり、すべてのカットに「狙い」がある |
| **04 能力ルーティング** | 実稼働スキーマを確認し、Wan 3 / Seedance 2.5 / MiniMax H3 / Kling 3 Omni / ローカルへ最適配分 | 品質レベルと課金権限を明確に分離 |
| **05 冪等実行** | フィンガープリントと `idempotency_key` で投入・監視・タイムアウト復旧し候補系譜を保存 | 二重課金ゼロ。すべての素材が正確なリクエストに遡れる |
| **06 アンチスロップ QA** | 12 コマ検品シート、スロー物理確認、無音コメディ可読性、ASR / A-B 音声聴き比べ | 実物エビデンスによる親採択後にのみ子ブロックを解禁 |
| **07 仮編集＆納品** | `--delivery` 検証後、仮編集／スマホ審片 HTML／EDL／剪映／`shot-manifest.json` を出力し `check_export.py` を実行 | 映像・物語・音声・カット点・字幕が技術＆初見ゲートを通過 |

<a id="model-routing"></a>

## プラットフォーム非依存のモデルルーティング

課金前には必ず利用中の実行面で最新の秒数上限・参照枚数・ネイティブ音声・解像度・料金・データ保持ポリシーを確認してください。

| モデル系統 | 最初に試す適材適所の役割 | 主な制約・注意点 |
|---|---|---|
| **Wan 3 / 3.0 Prime** | 20–30 秒の複数ビート長尺ブロック、R2V 複数話者ネイティブ会話、720p/1080p コスパ〜バランス運用 | R2V と前後フレーム固定は排他。入力動画は 30 秒予算を消費。後半の崩れを要確認 |
| **Seedance 2.5** | 重要シーンの 15–30 秒マルチモーダル会話、声質参照継続、局所 `edit`/`extend` 修復 | 1 参照 1 役割を徹底し過負荷を防止。不要な BGM 生成を明示抑制 |
| **Seedance 2.0 / Fast** | 4–15 秒の標準つなぎ・会話（`2.0`）および低コスト試作（`2.0 Fast`） | 長尺では継ぎ目が増える。Fast 採用時も最終 QA は省略不可 |
| **MiniMax H3 / H3 Max** | 4–15 秒の激しいアクション重点インサート、インパクト頂点、選択的 2K 表現、厳密な前後フレーム橋渡し | 通常カットに散らさず勝負カット（Hero Insert）に集中投下 |
| **Kling 3 Omni** | 5–15 秒の要素バインディング、内部マルチカット演出、キーフレーム橋渡し | アグリゲータごとにパラメータ差が大きい。内部カット数を抑え実物検証 |
| **LTX-2.5（セルフホスト）** | ローカル環境での初フレーム音画同時 I2V 検証（LTX-2.x Community License） | 本番投入前に単発 A/B 検証で VRAM・処理時間・口パク整合を記録 |
| **KittenTTS 2 Mini（CPU）** | クラウド不要の CPU ローカルナレーション試作（日本語・英語・仏語・独語など 16 言語） | int4 量子化を独立ナレーション軸に配置。標準中国語は別モデルを選択 |

秘密情報を含まないモデルカード雛形：[`model-card.wan3.example.yaml`](skills/dramake/assets/templates/model-card.wan3.example.yaml) · [`model-card.seedance25.example.yaml`](skills/dramake/assets/templates/model-card.seedance25.example.yaml)。

<a id="ecosystem"></a>

## エコシステム連携＆ 3 リポジトリ MCP マトリクス

Dramake は **Open AI Video Suite** 最後のピースである `dramake-mcp` を揃え、三リポジトリ共通の **`shot-manifest.json` v1.0**（標準 `tracks[]` `{id, kind, label}`、映像専用の `shots[]` + `media_kind`、分離された `audio_events[]`、`extensions.dramake`）でシームレスに連携します。詳細は [`mcp/README.md`](mcp/README.md) と [`mcp-bridges.md`](skills/dramake/references/en/mcp-bridges.md) を参照してください：

| スイート内リポジトリ | MCP サーバー | 起動コマンド | 制作ループ内の役割 |
|---|---|---|---|
| **Dramake**（本リポジトリ） | **[`dramake-mcp`](mcp/README.md)**（[`server.json`](mcp/server.json)） | `python3 mcp/dramake_mcp.py` | 外部依存ゼロ 7 ツール：初期化、13 CSV / `--delivery` 検証、予算計算、仮編集・スマホ審片・剪映・EDL・`shot-manifest.json` v1.0 |
| **[ClipForge](https://github.com/xixihhhh/clipforge)** | `clipforge-mcp v0.3.2` | `npx -y --package https://github.com/xixihhhh/clipforge/releases/download/v0.13.2/clipforge-mcp-0.3.2.tgz clipforge-mcp` | API キー不要の素材/TTS 仮合成、商品固定コマース動画、N×M A/B バリエーション量産 |
| **[HotClip](https://github.com/xixihhhh/hotclip)** | `hotclip-mcp v0.39.0` | `npx -y https://github.com/xixihhhh/hotclip/releases/download/v0.39.0/hotclip-mcp-0.39.0.tgz` | ローカル ASR 文字起こし、見どころ自動抽出、9:16 縦型リフレーム＆編集可能バイリンガル SRT |

**`ffmpeg-skill` や主要 NLE** とも直結し、`shot-manifest.json`、CMX 3600 `edit.edl`、`jianying/` を FFmpeg（`-16 LUFS`・J/L カット混音）、CapCut / 剪映、OpenCut、DaVinci Resolve にそのまま渡せます。

<a id="examples"></a>

## すぐ動かせる 6 つの制作サンプルパック

**6 つすべての制作パック**（および [30 秒クイック体験パック](examples/quick-try/README.en.md)）に CI 検証済みのマニフェストを同梱しており、クローン直後にオフラインで `validate_plan.py` を通せます。パック 1–2 は `--delivery`・書き出し検品用の実メディアを同梱し、パック 3–6 は未検品の生成動画を完成品と偽らず、物語に沿った完全 CSV マニフェスト（`block-manifest.csv`、`shot-plan.csv`、`edit-timeline.csv`）を収録しています：

| # | 制作パック | 構成と同梱マニフェスト | クローン直後に動くオフライン検証コマンド |
|---|---|---|---|
| **1** | **[*The Last Letter*（末班信）](examples/last-letter/README.en.md)** | 8 秒 9:16 同梱 MP4、絵コンテ、英中 SRT、`scenes.csv`、`--delivery` 清書 | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.en.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **2** | **[検品済み編集ハンドオフ](examples/edit-handoff/README.en.md)** | 36 秒ローカル素材、1.25 倍速 + `dissolve:0.5`、`output_sha256`、12 コマシート | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **3** | **[90 秒実写ファミリードラマ](examples/live-action-90s/README.en.md)** | *The Unclaimed Dinner*：4 ブロック・14 ショット・90 秒タイムライン＆ `cost-plan.csv` | `python3 scripts/validate_plan.py --block-manifest examples/live-action-90s/block-manifest.csv --shot-plan examples/live-action-90s/shot-plan.csv --timeline examples/live-action-90s/edit-timeline.csv --cost examples/live-action-90s/cost-plan.csv` |
| **4** | **[90 秒実写ペット短編](examples/standalone-90s/README.en.md)** | *The Cats Steal Back the Sun*：3 ブロック・12 ショット（物理ベクトル 6 項目＆無音ギャグ契約） | `python3 scripts/validate_plan.py --block-manifest examples/standalone-90s/block-manifest.csv --shot-plan examples/standalone-90s/shot-plan.csv --timeline examples/standalone-90s/edit-timeline.csv` |
| **5** | **[アンソロジー 1 話完結](examples/anthology-episode/README.en.md)** | *Night Shift Lost-and-Found*：4 ブロック・15 ショット、文字プレート（`TP_TICKET_01`）＆話者固定 | `python3 scripts/validate_plan.py --block-manifest examples/anthology-episode/block-manifest.csv --shot-plan examples/anthology-episode/shot-plan.csv --timeline examples/anthology-episode/edit-timeline.csv` |
| **6** | **[連続ショートドラマ](examples/serialized-episode/README.en.md)** | *Ten Minutes Before Closing*：4 ブロック・14 ショット＆話数横断 `story-memory.csv` | `python3 scripts/validate_plan.py --block-manifest examples/serialized-episode/block-manifest.csv --shot-plan examples/serialized-episode/shot-plan.csv --timeline examples/serialized-episode/edit-timeline.csv --story-memory examples/serialized-episode/story-memory.csv` |

<a id="docs"></a>

## ドキュメント・評価＆ローカル検証

| エントリー | 用途 |
|---|---|
| [English Skill](skills/dramake/SKILL.en.md) · [中文主 Skill](skills/dramake/SKILL.md) | フル制作ワークフロー、10 の鉄則、トリガー仕様 |
| [評価・決定的検証ドキュメント](docs/evaluation.md) · [中国語版](docs/evaluation.zh-CN.md) | オフラインで 100% 遮断できる 8 種の破綻パターン、32 件の構造化 eval（127 項目）、虚偽スコアなし |
| [`dramake-mcp` ガイド](mcp/README.md) · [`mcp/server.json`](mcp/server.json) | 外部依存ゼロ Python 3 stdio MCP サーバー導入ガイド |
| [演出・カメラ・ペーシング](skills/dramake/references/en/directing-camera-and-pacing.md) | 演出意図、カメラ契約、内部カット＆緩急設計 |
| [コメディ可読性＆アニメ的演技](skills/dramake/references/en/comedy-and-animated-performance.md) | マクロ反転、無音ギャグ契約、リアクション間合い、ハイブリッド演技 |
| [キャラ・音声・小道具ロック](skills/dramake/references/en/identity-voice-and-reference-locks.md) · [小道具バイブル](skills/dramake/assets/templates/en/prop-bible.md) | 人物・衣装・頻出小道具・後処理文字プレート・参照権威 |
| [空間ブロッキング](skills/dramake/references/en/spatial-blocking-and-world-state.md) · [シリーズ記憶](skills/dramake/references/en/series-memory-and-source-adaptation.md) | 空間アンカー、鏡面／巨物スケール、長編分割＆認知境界管理 |
| [モデルルーティング](skills/dramake/references/en/model-router.md) · [課金承認](skills/dramake/references/en/authorization-and-batch.md) | 実行時スキーマ検証、交換可能モデルカード、上限＆停止境界 |
| [物理整合＆破綻パターン](skills/dramake/references/en/physics-and-failure-modes.md) · [QA＆最小修復](skills/dramake/references/en/qa-and-repair.md) | 接触物理、運動ベクトル、ブラインド候補評価、最小単位リペア |
| [ジョブ復旧](skills/dramake/references/en/production-operations-and-recovery.md) · [編集＆公開](skills/dramake/references/en/editing-delivery-and-release.md) | 冪等キー、タイムアウト回収、編集可能納品、書き出し前検証 |
| [MCP 連携＆ `shot-manifest.json`](skills/dramake/references/en/mcp-bridges.md) | `dramake-mcp`・`clipforge-mcp`・`hotclip-mcp`・`ffmpeg-skill` 設定と v1.0 仕様 |
| [実測メモ](benchmarks/tested-observations.en.md) · [検証レポート](evals/benchmark-report.en.md) | 日付付き実測知見、32 ケース評価＆エビデンス境界 |

<details>
<summary><strong>ローカル検証コマンド（GitHub Actions CI と同一）</strong></summary>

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

## 導入・貢献・セキュリティ・ライセンス

- **公式サイト**: [xixihhhh.github.io/ai-short-drama-skill](https://xixihhhh.github.io/ai-short-drama-skill/)（[中文版](https://xixihhhh.github.io/ai-short-drama-skill/zh.html) · [`llms.txt`](docs/llms.txt)）
- **配布アーカイブ**: [`dist/dramake.skill`](dist/dramake.skill?raw=true) · [Releases](https://github.com/xixihhhh/ai-short-drama-skill/releases) · [Agent 導入ガイド](install.md)
- **コミュニティ＆ガバナンス**: [Contributing](CONTRIBUTING.en.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Security Policy](SECURITY.md) · [Privacy & Data Flow](PRIVACY.md) · [Issues](https://github.com/xixihhhh/ai-short-drama-skill/issues)
- **メタ情報**: [Changelog](CHANGELOG.en.md) · [Citation](CITATION.cff) · ライセンス：[MIT](LICENSE)

<div align="center">

**テキストから始め、証拠で検品し、断片を一本の映画へ。**

</div>
