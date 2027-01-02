#!/usr/bin/env python3
"""Multi-model tiered routing, over-limit shot splitting, and transparent budget planning for Dramake episodes.

All built-in unit rates are user-configurable reference estimates, NOT live provider API pricing.
Supply --rates <custom-rates.json> to override with your own account rates before spending.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
import math
from pathlib import Path
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from continuity_bible import load_json

PRICING_DISCLAIMER_EN = (
    "Reference planning rates only — user-configurable estimates, NOT live provider API pricing. "
    "Confirm live account pricing or override with --rates <custom-rates.json> before authorizing spend."
)
PRICING_DISCLAIMER_ZH = (
    "以下单价仅为用户可配置参考费率，并非各视频模型平台实时 API 报价；"
    "正式付费前请核实当前平台计费，或通过 --rates <custom-rates.json> 导入自有费率覆盖。"
)

DEFAULT_CURRENCY = "USD"
VALID_STRATEGIES = ("quality", "balanced", "economy")
COMMERCIAL_SAFE_LICENSE_TIERS = ("commercial-api", "open-weights-apache2")
VALID_LICENSE_TIERS = ("commercial-api", "open-weights-apache2", "open-weights-community", "local-owned")

# Deprecated models intercepted across baseline, shot preferences, and custom rate files.
DEPRECATED_MODELS: dict[str, dict[str, Any]] = {
    "sora": {
        "name": "OpenAI Sora",
        "retired_on": "2026-09-24",
        "alternatives": ["seedance-2.6", "muse-video-2", "magi-2", "magi-2.5", "veo-3.1"],
    },
    "sora-2": {
        "name": "OpenAI Sora 2",
        "retired_on": "2026-09-24",
        "alternatives": ["seedance-2.6", "muse-video-2", "magi-2", "magi-2.5", "veo-3.1"],
    },
    "sora-2-pro": {
        "name": "OpenAI Sora 2 Pro",
        "retired_on": "2026-09-24",
        "alternatives": ["seedance-2.6", "muse-video-2", "magi-2", "magi-2.5", "veo-3.1"],
    },
}

MODEL_ALIASES: dict[str, str] = {
    "meta-muse-video-2": "muse-video-2",
    "muse-2": "muse-video-2",
    "openai-sora": "sora",
    "openai-sora-2": "sora-2",
    "openai-sora-2-pro": "sora-2-pro",
    "doubao-seedance-2-6-261215": "seedance-2.6",
    "doubao-seedance-2-6-flash-261215": "seedance-2.6-flash",
    "wan3.0-video": "wan-3.0",
    "kling-v4-5": "kling-4.5",
    "minimax/video-h3": "minimax-h3",
    "sand-ai/magi-2/text-to-video": "magi-2",
    "sand-ai/magi-2.5/text-to-video": "magi-2.5",
    "meta/muse-video-2": "muse-video-2",
    "google/veo-3.1": "veo-3.1",
    "vidu/vidu-q3": "vidu-q3",
    "fal-ai/ltx-2/text-to-video/fast": "ltx-2",
    "ltx-2.5": "ltx-2.5-fast",
    "ltx2.5": "ltx-2.5-fast",
    "ltx2.5-fast": "ltx-2.5-fast",
    "lightricks/ltx-2.5-fast": "ltx-2.5-fast",
    "fal-ai/ltx-2.5/text-to-video/fast": "ltx-2.5-fast",
    "comfyui/ltx-2.5": "ltx-2.5-fast",
    "ltx2.5-pro": "ltx-2.5-pro",
    "lightricks/ltx-2.5-pro": "ltx-2.5-pro",
    "fal-ai/ltx-2.5/text-to-video/pro": "ltx-2.5-pro",
    "local/static-stock": "local-static-stock",
    "happy-wan": "happywan",
    "happywan-(wan-4.0)": "happywan",
    "wan-4.0": "happywan",
    "wan4.0": "happywan",
    "wan-4": "happywan",
    "alibaba/happywan": "happywan",
    "alibaba/happy-wan/text-to-video": "happywan",
}

# Configurable reference catalog aligned with skills/dramake/assets/templates/storyboard-profiles.json
DEFAULT_MODEL_CATALOG: dict[str, dict[str, Any]] = {
    "seedance-2.6": {
        "name": "Seedance 2.6",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Volcengine Ark); verify commercial ToS, likeness/voice rights, and platform AI-disclosure/C2PA labels.",
        "official_model_id": "doubao-seedance-2-6-261215",
        "tier": "flagship",
        "native_resolution": "1080p",
        "min_duration_s": 4.0,
        "generate_min_s": 4.0,
        "max_duration_s": 30.0,
        "unit_price_per_s": 0.12,
        "retry_factor": 1.25,
        "native_audio": True,
        "best_for": ["hero_dialogue_closeup", "narrative_medium"],
        "fallbacks": ["muse-video-2", "seedance-2.6-flash", "wan-3.0"],
    },
    "seedance-2.6-flash": {
        "name": "Seedance 2.6 Flash",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Volcengine Ark); verify commercial ToS, likeness/voice rights, and platform AI-disclosure/C2PA labels.",
        "official_model_id": "doubao-seedance-2-6-flash-261215",
        "tier": "balanced-fast",
        "native_resolution": "1080p",
        "min_duration_s": 4.0,
        "generate_min_s": 4.0,
        "max_duration_s": 30.0,
        "unit_price_per_s": 0.05,
        "retry_factor": 1.2,
        "native_audio": True,
        "best_for": ["transition_broll", "narrative_medium"],
        "fallbacks": ["wan-3.0", "muse-video-2"],
    },
    "magi-2": {
        "name": "MAGI-2",
        "lifecycle": "active",
        "license_tier": "open-weights-apache2",
        "provenance_disclosure": "Apache-2.0 open-weights model (Sand.ai MAGI-2, hosted or self-hosted); commercial use permitted under Apache-2.0—verify auxiliary encoder terms and AI disclosure labels.",
        "official_model_id": "sand-ai/magi-2/text-to-video",
        "tier": "flagship-moe",
        "native_resolution": "1080p",
        "min_duration_s": 4.0,
        "generate_min_s": 4.0,
        "max_duration_s": 30.0,
        "unit_price_per_s": 0.13,
        "retry_factor": 1.25,
        "native_audio": True,
        "best_for": ["complex_action", "narrative_medium", "hero_dialogue_closeup"],
        "fallbacks": ["magi-2.5", "seedance-2.6", "muse-video-2"],
    },
    "magi-2.5": {
        "name": "MAGI-2.5",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Sand.ai MAGI-2.5 flagship); confirm commercial ToS, reference asset rights, and AI provenance/C2PA disclosure.",
        "official_model_id": "sand-ai/magi-2.5/text-to-video",
        "tier": "flagship-hosted",
        "native_resolution": "1080p",
        "min_duration_s": 4.0,
        "generate_min_s": 4.0,
        "max_duration_s": 30.0,
        "unit_price_per_s": 0.15,
        "retry_factor": 1.2,
        "native_audio": True,
        "best_for": ["hero_dialogue_closeup", "complex_action", "narrative_medium"],
        "fallbacks": ["magi-2", "seedance-2.6", "kling-4.5"],
    },
    "muse-video-2": {
        "name": "Meta Muse Video 2",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Meta Muse Video 2); verify provider commercial terms, voice/likeness permissions, and platform AI-content disclosures.",
        "official_model_id": "meta/muse-video-2",
        "tier": "dialogue-value",
        "native_resolution": "720p",
        "resolution_note": "Native 720p 24fps; external post upscaling required if delivering 1080p/4K.",
        "min_duration_s": 4.0,
        "generate_min_s": 4.0,
        "max_duration_s": 30.0,
        "unit_price_per_s": 0.08,
        "retry_factor": 1.2,
        "native_audio": True,
        "best_for": ["hero_dialogue_closeup", "narrative_medium"],
        "fallbacks": ["seedance-2.6-flash", "vidu-q3", "wan-3.0"],
    },
    "veo-3.1": {
        "name": "Veo 3.1",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Google Veo 3.1); SynthID watermarking and Google AI commercial terms apply.",
        "official_model_id": "google/veo-3.1",
        "tier": "cinema-flagship",
        "native_resolution": "1080p",
        "min_duration_s": 4.0,
        "generate_min_s": 4.0,
        "max_duration_s": 8.0,
        "allowed_durations_s": [4, 6, 8],
        "unit_price_per_s": 0.14,
        "retry_factor": 1.2,
        "native_audio": True,
        "best_for": ["hero_dialogue_closeup", "complex_action"],
        "fallbacks": ["seedance-2.6", "magi-2", "minimax-h3"],
    },
    "vidu-q3": {
        "name": "Vidu Q3",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Shengshu Vidu Q3); verify commercial subscription rights, character reference ownership, and AI disclosure compliance.",
        "official_model_id": "vidu/vidu-q3",
        "tier": "character-lock",
        "native_resolution": "1080p",
        "min_duration_s": 1.0,
        "generate_min_s": 1.0,
        "max_duration_s": 16.0,
        "unit_price_per_s": 0.07,
        "retry_factor": 1.2,
        "native_audio": True,
        "best_for": ["hero_dialogue_closeup", "narrative_medium"],
        "fallbacks": ["muse-video-2", "seedance-2.6-flash", "wan-3.0"],
    },
    "wan-3.0": {
        "name": "Wan 3.0",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Alibaba DashScope); verify commercial ToS, reference asset rights, and AI provenance disclosures.",
        "official_model_id": "wan3.0-video",
        "tier": "value",
        "native_resolution": "1080p",
        "min_duration_s": 5.0,
        "generate_min_s": 5.0,
        "max_duration_s": 30.0,
        "unit_price_per_s": 0.04,
        "retry_factor": 1.2,
        "native_audio": True,
        "best_for": ["narrative_medium", "transition_broll"],
        "fallbacks": ["seedance-2.6-flash", "muse-video-2"],
    },
    "happywan": {
        "name": "HappyWan (Wan 4.0)",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Alibaba DashScope HappyWan / Wan 4.0); verify commercial ToS, multi-reference clearances, and AI content disclosure labels.",
        "official_model_id": "happywan",
        "clipforge_model_id": "happywan",
        "muxgate_model_id": "happywan",
        "nodereel_model_id": "alibaba/happywan",
        "provider_model_ids": {
            "dashscope": "happywan",
            "clipforge": "happywan",
            "muxgate": "happywan",
            "openrouter": "alibaba/happywan",
            "nodereel": "alibaba/happywan",
            "fal": "alibaba/happy-wan/text-to-video",
        },
        "tier": "flagship-longtake",
        "native_resolution": "1080p",
        "min_duration_s": 2.0,
        "generate_min_s": 2.0,
        "max_duration_s": 45.0,
        "unit_price_per_s": 0.11,
        "retry_factor": 1.2,
        "native_audio": True,
        "best_for": ["hero_dialogue_closeup", "narrative_medium"],
        "fallbacks": ["magi-2.5", "seedance-2.6", "wan-3.0"],
    },
    "happywan-prime": {
        "name": "HappyWan Prime (Accelerated)",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Alibaba DashScope HappyWan Prime); verify commercial ToS, multi-reference clearances, and AI content disclosure labels.",
        "official_model_id": "happywan-prime",
        "clipforge_model_id": "happywan-prime",
        "muxgate_model_id": "happywan-prime",
        "nodereel_model_id": "alibaba/happywan",
        "provider_model_ids": {
            "dashscope": "happywan-prime",
            "clipforge": "happywan-prime",
            "muxgate": "happywan-prime",
            "openrouter": "alibaba/happywan",
            "nodereel": "alibaba/happywan",
            "fal": "alibaba/happy-wan/text-to-video",
        },
        "tier": "balanced-longtake",
        "native_resolution": "1080p",
        "min_duration_s": 2.0,
        "generate_min_s": 2.0,
        "max_duration_s": 45.0,
        "unit_price_per_s": 0.085,
        "retry_factor": 1.2,
        "native_audio": True,
        "best_for": ["hero_dialogue_closeup", "narrative_medium"],
        "fallbacks": ["happywan", "muse-video-2", "wan-3.0"],
    },
    "kling-4.5": {
        "name": "Kling 4.5",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (Kling); verify commercial plan rights, likeness clearances, and AI content disclosure requirements.",
        "official_model_id": "kling-v4-5",
        "tier": "action-flagship",
        "native_resolution": "1080p",
        "min_duration_s": 10.0,
        "generate_min_s": 10.0,
        "max_duration_s": 45.0,
        "unit_price_per_s": 0.11,
        "retry_factor": 1.3,
        "native_audio": True,
        "best_for": ["complex_action"],
        "fallbacks": ["magi-2", "minimax-h3", "wan-3.0"],
    },
    "minimax-h3": {
        "name": "MiniMax H3",
        "lifecycle": "active",
        "license_tier": "commercial-api",
        "provenance_disclosure": "Commercial hosted API (MiniMax); verify commercial API ToS, audio/voice consent, and AI provenance disclosure.",
        "official_model_id": "minimax/video-h3",
        "tier": "hero-insert",
        "native_resolution": "1080p",
        "min_duration_s": 2.0,
        "generate_min_s": 4.0,
        "max_duration_s": 15.0,
        "unit_price_per_s": 0.09,
        "retry_factor": 1.25,
        "native_audio": True,
        "best_for": ["complex_action", "static_insert"],
        "fallbacks": ["seedance-2.6-flash", "wan-3.0"],
    },
    "ltx-2": {
        "name": "LTX-2 (Open Weights / Local)",
        "lifecycle": "active",
        "license_tier": "open-weights-community",
        "provenance_disclosure": "Lightricks LTX Community License (open weights); verify revenue-threshold commercial licensing and AI provenance disclosure before commercial ad/overseas distribution.",
        "official_model_id": "fal-ai/ltx-2/text-to-video/fast",
        "tier": "open-local",
        "native_resolution": "4k",
        "pricing_note": "Local ComfyUI/open-weights default $0.00/s (override via --rates for cloud endpoints, e.g. ~$0.04/s).",
        "min_duration_s": 2.0,
        "generate_min_s": 2.0,
        "max_duration_s": 20.0,
        "unit_price_per_s": 0.0,
        "retry_factor": 1.15,
        "native_audio": True,
        "best_for": ["narrative_medium", "transition_broll", "complex_action"],
        "fallbacks": ["wan-3.0", "muse-video-2"],
    },
    "ltx-2.5-fast": {
        "name": "LTX-2.5 Fast (1440p Multi-Shot / A2V)",
        "lifecycle": "active",
        "license_tier": "open-weights-community",
        "provenance_disclosure": "Lightricks LTX-2.5 Community License (open weights); verify revenue-threshold commercial licensing ($10M cap or current terms) and C2PA/AI disclosure before commercial ad or overseas drama delivery.",
        "official_model_id": "fal-ai/ltx-2.5/text-to-video/fast",
        "clipforge_model_id": "fal-ai/ltx-2.5/text-to-video/fast",
        "muxgate_model_id": "ltx-2.5-fast",
        "nodereel_model_id": "fal-ai/ltx-2.5/text-to-video/fast",
        "provider_model_ids": {
            "fal": "fal-ai/ltx-2.5/text-to-video/fast",
            "muxgate": "ltx-2.5-fast",
            "comfyui": "comfyui/ltx-2.5",
        },
        "tier": "open-fast-multishot",
        "native_resolution": "1440p",
        "pricing_note": "Configurable cloud reference $0.04/s (override via --rates to $0.00/s for local ComfyUI/open-weights runs).",
        "min_duration_s": 2.0,
        "generate_min_s": 2.0,
        "max_duration_s": 20.0,
        "unit_price_per_s": 0.04,
        "retry_factor": 1.15,
        "native_audio": True,
        "best_for": ["complex_action", "narrative_medium", "transition_broll"],
        "fallbacks": ["wan-3.0", "magi-2", "muse-video-2"],
    },
    "ltx-2.5-pro": {
        "name": "LTX-2.5 Pro (DFR Fine-Face & Short-Text)",
        "lifecycle": "active",
        "license_tier": "open-weights-community",
        "provenance_disclosure": "Lightricks LTX-2.5 Community License (open weights); verify revenue-threshold commercial licensing ($10M cap or current terms) and C2PA/AI disclosure before commercial ad or overseas drama delivery.",
        "official_model_id": "fal-ai/ltx-2.5/text-to-video/pro",
        "clipforge_model_id": "fal-ai/ltx-2.5/text-to-video/pro",
        "muxgate_model_id": "ltx-2.5-pro",
        "nodereel_model_id": "fal-ai/ltx-2.5/text-to-video/pro",
        "provider_model_ids": {
            "fal": "fal-ai/ltx-2.5/text-to-video/pro",
            "muxgate": "ltx-2.5-pro",
            "comfyui": "comfyui/ltx-2.5",
        },
        "tier": "open-pro-dfr",
        "native_resolution": "1080p",
        "pricing_note": "Configurable cloud reference $0.06/s (override via --rates to $0.00/s for local ComfyUI/open-weights runs).",
        "min_duration_s": 2.0,
        "generate_min_s": 2.0,
        "max_duration_s": 10.0,
        "unit_price_per_s": 0.06,
        "retry_factor": 1.2,
        "native_audio": True,
        "best_for": ["hero_dialogue_closeup", "static_insert"],
        "fallbacks": ["muse-video-2", "vidu-q3", "wan-3.0"],
    },
    "local-static-stock": {
        "name": "Local Static / Stock Library",
        "lifecycle": "active",
        "license_tier": "local-owned",
        "provenance_disclosure": "Studio-owned local static plate or licensed stock library asset; verify underlying stock/font/prop clearances before commercial distribution.",
        "official_model_id": "local/static-stock",
        "tier": "local-zero-api",
        "native_resolution": "source",
        "min_duration_s": 0.5,
        "generate_min_s": 0.5,
        "max_duration_s": 60.0,
        "unit_price_per_s": 0.0,
        "retry_factor": 1.0,
        "native_audio": False,
        "best_for": ["static_insert", "transition_broll"],
        "fallbacks": ["seedance-2.6-flash", "wan-3.0"],
    },
}

SHOT_TYPE_LABELS: dict[str, tuple[str, str]] = {
    "hero_dialogue_closeup": ("Hero Dialogue / Close-Up", "主角特写 / 口播情绪"),
    "complex_action": ("Complex Action / Contact", "复杂动作交互"),
    "narrative_medium": ("Narrative Medium", "常规叙事调度"),
    "transition_broll": ("Transition / Establishing B-Roll", "过渡空镜"),
    "static_insert": ("Static Prop Insert / Plate", "静物插镜 / 素材复用"),
}

STATIC_KEYWORDS = (
    "static insert", "still", "freeze", "title card", "text plate", "stock", "b-roll still",
    "macro-tabletop", "tabletop-close", "prop-evidence", "letter on table", "clock face", "photo",
    "signboard", "静物", "插镜", "道具静物", "定格", "文字板", "素材库", "空镜定格",
)
BROLL_KEYWORDS = (
    "establishing", "establish empty", "b-roll", "broll", "transition", "skyline", "exterior",
    "corridor", "rain on window", "empty street", "station roof", "wide shot", "ews",
    "空镜", "过渡", "转场", "环境", "外景", "全景空镜", "城市",
)
ACTION_KEYWORDS = (
    "fight", "chase", "crash", "slam", "grab", "throw", "run", "jump", "fall", "shatter", "collision",
    "impact", "struggle", "door slam", "whip", "pulls it smoothly", "pivots inward", "物理撞击",
    "打斗", "追逐", "撞", "抓", "摔", "交接", "奔跑", "急甩",
)
HERO_KEYWORDS = (
    "close-up", "closeup", "close up", "close-two-shot", "ecu", "cu", "monologue", "tear", "cry",
    "whisper", "confess", "emotional", "recognition", "reaction", "lip-sync", "speaking",
    "特写", "口播", "情绪", "泪", "眼神", "独白", "质问", "反转", "高潮",
)
MULTI_REF_KEYWORDS = (
    "multi-ref", "video_edit", "video_extend", "relight", "repaint", "重绘", "多参考", "多人长镜",
)


def _normalize_model_key(raw: str) -> str:
    key = str(raw).strip().lower().replace(" ", "-")
    return MODEL_ALIASES.get(key, key)


def _check_not_deprecated(raw: str, context: str) -> str:
    norm = _normalize_model_key(raw)
    if norm in DEPRECATED_MODELS:
        dep = DEPRECATED_MODELS[norm]
        alts = ", ".join(dep["alternatives"])
        raise ValueError(
            f"Deprecated model {raw!r} in {context}: {dep['name']} (OpenAI Sora API) was retired on "
            f"{dep['retired_on']}. Switch to an active model such as {alts}."
        )
    return norm


def _money(value: float | Decimal) -> float:
    return float(Decimal(str(value)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return default
    return num if math.isfinite(num) else default


def _deep_copy_catalog() -> dict[str, dict[str, Any]]:
    return json.loads(json.dumps(DEFAULT_MODEL_CATALOG))


def load_rates(rates_path: Path | None) -> tuple[dict[str, dict[str, Any]], str, str, str]:
    catalog = _deep_copy_catalog()
    currency = DEFAULT_CURRENCY
    rates_source = "built-in-configurable-reference"
    rates_label = "Built-in user-configurable reference rates (not live API pricing)"

    if rates_path is None:
        return catalog, currency, rates_source, rates_label

    raw = load_json(rates_path)
    if not isinstance(raw, dict):
        raise ValueError("Custom rates file must be a JSON object.")

    if isinstance(raw.get("currency"), str) and raw["currency"].strip():
        currency = raw["currency"].strip().upper()
    if isinstance(raw.get("rates_label"), str) and raw["rates_label"].strip():
        rates_label = raw["rates_label"].strip()
    else:
        rates_label = f"User custom rates ({rates_path.name})"
    rates_source = str(rates_path)

    model_overrides = raw.get("models") if isinstance(raw.get("models"), dict) else raw
    for key, val in model_overrides.items():
        if key in {"currency", "rates_label", "pricing_disclaimer", "schema", "as_of"}:
            continue
        norm_key = _check_not_deprecated(key, "custom rates")
        if norm_key not in catalog:
            raise ValueError(f"Unknown model key in custom rates: {key!r}")
        entry = catalog[norm_key]
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            price = float(val)
            if not math.isfinite(price) or price < 0:
                raise ValueError(f"Invalid unit_price_per_s for {norm_key}")
            entry["unit_price_per_s"] = price
        elif isinstance(val, dict):
            for num_field in ("unit_price_per_s", "min_duration_s", "generate_min_s", "max_duration_s", "retry_factor"):
                if num_field in val:
                    v = val[num_field]
                    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                        raise ValueError(f"Invalid numeric field {num_field} for {norm_key}")
                    if num_field == "unit_price_per_s" and v < 0:
                        raise ValueError(f"Negative unit_price_per_s for {norm_key}")
                    if num_field != "unit_price_per_s" and v <= 0:
                        raise ValueError(f"{num_field} must be positive for {norm_key}")
                    entry[num_field] = float(v)
            if entry["min_duration_s"] > entry["max_duration_s"]:
                raise ValueError(f"min_duration_s exceeds max_duration_s for {norm_key}")
            if "generate_min_s" in val and entry["generate_min_s"] > entry["max_duration_s"]:
                raise ValueError(f"generate_min_s exceeds max_duration_s for {norm_key}")
        else:
            raise ValueError(f"Rate override for {norm_key} must be a number or object")

    return catalog, currency, rates_source, rates_label


def _load_episode_shots(input_path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input episode file not found: {input_path}")

    if input_path.suffix.lower() == ".csv":
        with input_path.open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        if not rows:
            raise ValueError(f"Empty CSV shot plan: {input_path}")
        shots: list[dict[str, Any]] = []
        cursor = 0.0
        for idx, row in enumerate(rows, 1):
            sid = (row.get("shot_id") or row.get("event_id") or f"S{idx:02d}").strip()
            pref_model = (row.get("model") or row.get("selected_route") or "").strip()
            if pref_model:
                _check_not_deprecated(pref_model, f"shot {sid}")
            start_s = _safe_float(row.get("timeline_in_s") or row.get("start_s"), cursor)
            end_s = _safe_float(row.get("timeline_out_s") or row.get("end_s"), 0.0)
            dur = _safe_float(row.get("duration_s"), end_s - start_s if end_s > start_s else 3.0)
            if dur <= 0:
                dur = 3.0
            tl_in = cursor
            tl_out = round(cursor + dur, 6)
            cursor = tl_out
            shots.append({
                "id": sid,
                "title": (row.get("directorial_intention") or row.get("subject_action") or row.get("narrative_job") or sid).strip(),
                "prompt": " ; ".join(
                    v.strip() for v in (
                        row.get("subject_action", ""),
                        row.get("camera_path", ""),
                        row.get("dialogue_or_sound", ""),
                        row.get("physical_contact_points", ""),
                    ) if v and v.strip()
                ),
                "shot_type": (row.get("shot_type") or "").strip(),
                "shot_size": (row.get("shot_size") or row.get("camera_start") or "").strip(),
                "impact_role": (row.get("impact_role") or "").strip(),
                "has_dialogue": bool((row.get("speaker_binding") or "").strip() or (":" in (row.get("dialogue_or_sound") or ""))),
                "has_contact": bool((row.get("impact_role") or "").strip().lower() in {"peak", "collision", "impact", "climax"}),
                "has_text_plate": bool((row.get("text_plate_ids") or "").strip()),
                "reference_count": 0,
                "preferred_model": _normalize_model_key(pref_model) if pref_model else "",
                "duration_s": round(dur, 6),
                "timeline_in_s": round(tl_in, 6),
                "timeline_out_s": round(tl_out, 6),
                "aspect_ratio": (row.get("aspect_ratio") or "9:16").strip() or "9:16",
                "source_uri": (row.get("source_uri") or f"{sid.lower()}.mp4").strip(),
            })
        meta = {
            "project_id": input_path.stem,
            "episode_id": "ep01",
            "title": input_path.stem,
            "aspect_ratio": shots[0].get("aspect_ratio", "9:16"),
            "fps": 24.0,
        }
        return meta, shots

    data = load_json(input_path)
    if not isinstance(data, dict) or not isinstance(data.get("shots"), list) or not data["shots"]:
        raise ValueError(f"Expected JSON with a nonempty shots[] list: {input_path}")

    shots = []
    cursor = 0.0
    default_ar = str(data.get("aspect_ratio") or "9:16")
    for idx, raw in enumerate(data["shots"], 1):
        if not isinstance(raw, dict):
            continue
        sid = str(raw.get("id") or raw.get("shot_id") or f"S{idx:02d}").strip()
        pref_raw = str(raw.get("model") or raw.get("model_route") or "").strip()
        pref_norm = _check_not_deprecated(pref_raw, f"shot {sid}") if pref_raw else ""
        dur = _safe_float(raw.get("duration_s"), 0.0)
        tl_in = _safe_float(raw.get("timeline_in_s"), cursor)
        tl_out = _safe_float(raw.get("timeline_out_s"), tl_in + dur if dur > 0 else tl_in + 3.0)
        if dur <= 0:
            dur = max(0.5, round(tl_out - tl_in, 6))
            tl_out = round(tl_in + dur, 6)
        cursor = tl_out
        beats = raw.get("beats") if isinstance(raw.get("beats"), list) else []
        beat_dialogue = any(isinstance(b, dict) and b.get("dialogue") for b in beats)
        beat_text = " ".join(
            f"{b.get('action', '')} {b.get('dialogue', '')} {b.get('sfx', '')}"
            for b in beats if isinstance(b, dict)
        )
        prompt = " ".join(
            str(x).strip()
            for x in (raw.get("prompt"), raw.get("subject"), raw.get("camera"), beat_text)
            if x and str(x).strip()
        )
        refs = raw.get("references") if isinstance(raw.get("references"), list) else []
        ref_count = int(raw.get("reference_count") or len(refs))
        shots.append({
            "id": sid,
            "title": str(raw.get("title") or raw.get("subject") or sid).strip(),
            "prompt": prompt,
            "shot_type": str(raw.get("shot_type") or raw.get("category") or "").strip(),
            "shot_size": str(raw.get("shot_size") or "").strip(),
            "impact_role": str(raw.get("impact_role") or "").strip(),
            "has_dialogue": bool(raw.get("subtitles") or raw.get("dialogue") or beat_dialogue or raw.get("native_audio")),
            "has_contact": bool(raw.get("physical_contact") or raw.get("complex_action")),
            "reference_count": ref_count,
            "mode": str(raw.get("mode") or "").strip().lower(),
            "preferred_model": pref_norm,
            "duration_s": round(dur, 6),
            "timeline_in_s": round(tl_in, 6),
            "timeline_out_s": round(tl_out, 6),
            "aspect_ratio": str(raw.get("aspect_ratio") or default_ar),
            "source_uri": str(raw.get("source_uri") or f"{sid.lower()}.mp4"),
            "characters": raw.get("characters") if isinstance(raw.get("characters"), list) else [],
        })

    if not shots:
        raise ValueError(f"No valid shots found in {input_path}")

    meta = {
        "project_id": str(data.get("project_id") or data.get("episode_id") or input_path.stem),
        "episode_id": str(data.get("episode_id") or "ep01"),
        "title": str(data.get("title") or input_path.stem),
        "aspect_ratio": default_ar,
        "fps": _safe_float(data.get("fps"), 24.0),
    }
    return meta, shots


def classify_shot(shot: dict[str, Any], index: int, total: int) -> tuple[str, str]:
    explicit = str(shot.get("shot_type") or "").strip().lower().replace("-", "_").replace(" ", "_")
    alias_map = {
        "hero": "hero_dialogue_closeup",
        "closeup": "hero_dialogue_closeup",
        "close_up": "hero_dialogue_closeup",
        "dialogue": "hero_dialogue_closeup",
        "hero_dialogue_closeup": "hero_dialogue_closeup",
        "emotion": "hero_dialogue_closeup",
        "action": "complex_action",
        "complex_action": "complex_action",
        "combat": "complex_action",
        "physics": "complex_action",
        "medium": "narrative_medium",
        "narrative": "narrative_medium",
        "narrative_medium": "narrative_medium",
        "broll": "transition_broll",
        "transition": "transition_broll",
        "transition_broll": "transition_broll",
        "establishing": "transition_broll",
        "static": "static_insert",
        "insert": "static_insert",
        "prop_insert": "static_insert",
        "static_insert": "static_insert",
        "stock": "static_insert",
    }
    if explicit in alias_map:
        return alias_map[explicit], f"explicit shot_type={explicit}"

    blob = f"{shot.get('title', '')} {shot.get('prompt', '')} {shot.get('shot_size', '')} {shot.get('impact_role', '')}".lower()
    size = str(shot.get("shot_size") or "").strip().upper()
    impact = str(shot.get("impact_role") or "").strip().lower()
    if shot.get("has_text_plate") or any(kw in blob for kw in STATIC_KEYWORDS) or (size in {"INS", "INSERT"} and not shot.get("has_dialogue")):
        return "static_insert", "matched static/prop insert cues"
    if shot.get("has_contact") or impact in {"peak", "collision", "impact", "climax"} or any(kw in blob for kw in ACTION_KEYWORDS):
        return "complex_action", "matched high-motion or physical-contact cues"
    if any(kw in blob for kw in HERO_KEYWORDS) or size in {"CU", "ECU", "CLOSE-UP", "CLOSE-TWO-SHOT"} or shot.get("has_dialogue"):
        return "hero_dialogue_closeup", "matched hero close-up / emotional dialogue cues"
    if any(kw in blob for kw in BROLL_KEYWORDS) or (size in {"EWS", "WS", "WIDE"} and not shot.get("has_dialogue")):
        return "transition_broll", "matched establishing / transition b-roll cues"
    return "narrative_medium", "default mid-tier narrative coverage"


def _is_heavy_multiref_or_edit(shot: dict[str, Any]) -> bool:
    if int(shot.get("reference_count") or 0) > 20:
        return True
    if shot.get("mode") in {"video_edit", "video_extend"}:
        return True
    blob = f"{shot.get('title', '')} {shot.get('prompt', '')}".lower()
    return any(kw in blob for kw in MULTI_REF_KEYWORDS)


def _select_model(
    shot_type: str,
    duration_s: float,
    strategy: str,
    is_anchor_beat: bool,
    shot: dict[str, Any] | None = None,
) -> tuple[str, int, str]:
    """Return (model_key, candidates, routing_reason)."""
    shot_info = shot or {}
    heavy_edit = _is_heavy_multiref_or_edit(shot_info)

    if strategy == "quality":
        if shot_type == "hero_dialogue_closeup":
            if duration_s > 30.0:
                return "happywan", 2, "quality: uninterrupted >30s–45s long-take dialogue routed to HappyWan (Wan 4.0) without splitting"
            if heavy_edit or duration_s >= 16.0:
                return "magi-2.5", 2, "quality: long/multi-ref flagship performance routed to MAGI-2.5 (70 refs, 1080p 25fps)"
            if duration_s in (4.0, 6.0, 8.0) and not is_anchor_beat:
                return "veo-3.1", 1, "quality: discrete 4/6/8s cinema-grade dialogue close-up on Veo 3.1"
            if is_anchor_beat:
                return "seedance-2.6", 2, "quality: hook/climax multimodal dialogue lock on Seedance 2.6"
            return "seedance-2.6", 1, "quality: flagship multimodal dialogue & micro-expression lock on Seedance 2.6"
        if shot_type == "complex_action":
            if duration_s > 30.0:
                return "kling-4.5", 2, "quality: extended >30s momentum trajectory routed to Kling 4.5"
            if heavy_edit or duration_s >= 12.0:
                return "magi-2.5", 2, "quality: high-complexity multi-ref action scene routed to MAGI-2.5"
            if duration_s in (4.0, 6.0, 8.0):
                return "veo-3.1", 2, "quality: cinematic 4/6/8s action peak on Veo 3.1"
            return "magi-2", 2, "quality: 1080p 25fps stereo multi-cut action routed to MAGI-2"
        if shot_type == "narrative_medium":
            if duration_s > 30.0:
                return "happywan", 1, "quality: uninterrupted >30s–45s continuous narrative take on HappyWan (Wan 4.0)"
            if heavy_edit or duration_s >= 15.0:
                return "magi-2.5", 1, "quality: long multi-ref narrative sequence on MAGI-2.5"
            return "magi-2", 1, "quality: 1080p 25fps multi-cut narrative staging on MAGI-2"
        if shot_type == "transition_broll":
            if duration_s in (4.0, 6.0, 8.0):
                return "veo-3.1", 1, "quality: cinematic 4/6/8s establishing b-roll on Veo 3.1"
            return "magi-2", 1, "quality: high-fidelity atmospheric transition on MAGI-2"
        return ("minimax-h3", 1, "quality: hero insert on MiniMax H3") if (duration_s <= 8.0 and is_anchor_beat) else (
            "local-static-stock", 1, "quality: local frozen prop plate"
        )

    if strategy == "economy":
        if shot_type == "hero_dialogue_closeup":
            return "muse-video-2", 1, "economy: high-value native dialogue & voice directing on Meta Muse Video 2 ($0.08/s ref, 720p native)"
        if shot_type == "complex_action":
            return "ltx-2.5-fast", 1, "economy: LTX-2.5 Fast (1440p multi-shot + native audio/A2V, configurable $0.04/s cloud ref or $0.00/s local)"
        if shot_type == "narrative_medium":
            return "ltx-2", 1, "economy: open-weights single-pass LTX-2 local/low-cost narrative coverage"
        if shot_type == "transition_broll":
            return "local-static-stock", 1, "economy: stock/local ambient b-roll avoids API spend"
        return "local-static-stock", 1, "economy: local static insert / text plate at zero API cost"

    # balanced (default)
    if shot_type == "hero_dialogue_closeup":
        if duration_s > 30.0:
            return "happywan", 1, "balanced: uninterrupted >30s–45s long-take dialogue routed to HappyWan (Wan 4.0) to avoid splitting"
        if is_anchor_beat:
            return "seedance-2.6", 2, "balanced: reserve flagship Seedance 2.6 for hook/climax hero close-up"
        if duration_s < 4.0:
            return "vidu-q3", 1, "balanced: short (<4s) character-locked zh/en/ja dialogue on Vidu Q3"
        return "muse-video-2", 1, "balanced: high-value dialogue acting routed to Meta Muse Video 2 ($0.08/s ref, 720p native)"
    if shot_type == "complex_action":
        if duration_s > 30.0:
            return "kling-4.5", 1, "balanced: extended continuous action (>30s) routed to Kling 4.5"
        if duration_s >= 10.0:
            return "magi-2", (2 if is_anchor_beat else 1), "balanced: complex big-scene action routed to MAGI-2 (1080p 25fps stereo)"
        return "minimax-h3", (2 if is_anchor_beat else 1), "balanced: crisp short action insert on MiniMax H3"
    if shot_type == "narrative_medium":
        if duration_s > 30.0:
            return "happywan", 1, "balanced: >30s–45s continuous narrative take routed to HappyWan (Wan 4.0) without splitting"
        if heavy_edit or duration_s >= 15.0:
            return "magi-2", 1, "balanced: complex multi-beat scene routed to MAGI-2"
        if duration_s < 5.0:
            return "seedance-2.6-flash", 1, "balanced: short narrative beat (<5s) fits Seedance 2.6 Flash"
        return "wan-3.0", 1, "balanced: steady narrative coverage on Wan 3.0"
    if shot_type == "transition_broll":
        if duration_s <= 4.0:
            return "seedance-2.6-flash", 1, "balanced: fast transition b-roll on Seedance 2.6 Flash"
        return "wan-3.0", 1, "balanced: longer atmospheric transition on Wan 3.0"
    return "local-static-stock", 1, "balanced: static prop/text insert handled locally without API spend"


def _enforce_commercial_safe(
    model_key: str,
    shot_type: str,
    duration_s: float,
    strategy: str,
    route_reason: str,
    catalog: dict[str, dict[str, Any]],
) -> tuple[str, str]:
    """Ensure the chosen route belongs strictly to commercial-api or open-weights-apache2."""
    spec = catalog[model_key]
    if spec["license_tier"] in COMMERCIAL_SAFE_LICENSE_TIERS:
        return model_key, route_reason

    orig_tier = spec["license_tier"]
    if shot_type == "hero_dialogue_closeup":
        replacement = "muse-video-2"
    elif shot_type == "complex_action":
        if strategy == "economy":
            replacement = "seedance-2.6-flash" if duration_s < 5.0 else "wan-3.0"
        elif duration_s > 30.0:
            replacement = "kling-4.5"
        elif duration_s >= 10.0:
            replacement = "magi-2"
        else:
            replacement = "minimax-h3"
    else:
        replacement = "seedance-2.6-flash" if duration_s < 5.0 else "wan-3.0"

    new_tier = catalog[replacement]["license_tier"]
    return (
        replacement,
        f"{route_reason} [commercial-safe-only: replaced {model_key} ({orig_tier}) -> {replacement} ({new_tier})]",
    )


def split_duration_exact(duration_s: float, max_duration_s: float) -> list[float]:
    """Split a duration exceeding max_duration_s into balanced sub-durations summing exactly to duration_s."""
    dur_ms = int(round(duration_s * 1000))
    max_ms = int(round(max_duration_s * 1000))
    if dur_ms <= max_ms:
        return [round(dur_ms / 1000.0, 3)]

    count = (dur_ms + max_ms - 1) // max_ms
    # Prefer whole-second pieces when the input duration is already a whole number of seconds.
    if dur_ms % 1000 == 0 and max_ms >= 1000:
        dur_int = dur_ms // 1000
        base_s, rem_s = divmod(dur_int, count)
        pieces_s = [float(base_s + (1 if i < rem_s else 0)) for i in range(count)]
        if all(p <= max_duration_s + 1e-9 for p in pieces_s):
            return pieces_s

    base_ms, rem_ms = divmod(dur_ms, count)
    pieces_ms = [base_ms + (1 if i < rem_ms else 0) for i in range(count)]
    return [round(ms / 1000.0, 3) for ms in pieces_ms]


def _billable_gen_seconds(part_dur: float, spec: dict[str, Any]) -> tuple[float, str | None]:
    allowed = spec.get("allowed_durations_s")
    if allowed:
        for slot in sorted(float(x) for x in allowed):
            if slot >= part_dur - 1e-6:
                if slot > part_dur + 1e-6:
                    return slot, f"Generate {slot:g}s ({spec['name']} discrete slot) and trim to {part_dur:g}s in edit."
                return slot, None
        max_slot = float(max(allowed))
        return max_slot, None

    gen_s = max(part_dur, spec["generate_min_s"])
    if gen_s > part_dur + 1e-6:
        return gen_s, f"Generate {gen_s:g}s (model min) and trim to {part_dur:g}s in edit."
    return gen_s, None


def _single_model_baseline(
    shots: list[dict[str, Any]],
    model_key: str,
    catalog: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    spec = catalog[model_key]
    total_units = 0
    total_gen_s = 0.0
    expected_cost = Decimal("0")
    cap_cost = Decimal("0")
    rate = Decimal(str(spec["unit_price_per_s"]))
    retry = Decimal(str(spec["retry_factor"]))

    for sh in shots:
        parts = split_duration_exact(sh["duration_s"], spec["max_duration_s"])
        for part_s in parts:
            gen_s, _ = _billable_gen_seconds(part_s, spec)
            total_units += 1
            total_gen_s += gen_s
            unit_cost = rate * Decimal(str(gen_s))
            expected_cost += unit_cost * retry
            cap_cost += unit_cost * Decimal(str(max(1.5, float(retry) * 1.25)))

    return {
        "model": model_key,
        "official_model_id": spec["official_model_id"],
        "model_name": spec["name"],
        "license_tier": spec["license_tier"],
        "unit_price_per_s": spec["unit_price_per_s"],
        "execution_units": total_units,
        "total_generate_s": round(total_gen_s, 3),
        "expected_cost": _money(expected_cost),
        "cap_cost": _money(cap_cost),
        "pricing_note": "Configurable reference estimate",
    }


def optimize_episode_budget(
    input_path: Path,
    *,
    strategy: str = "balanced",
    rates_path: Path | None = None,
    baseline_model: str = "seedance-2.6",
    commercial_safe_only: bool = False,
) -> dict[str, Any]:
    if strategy not in VALID_STRATEGIES:
        raise ValueError(f"Unsupported strategy {strategy!r}; choose from {', '.join(VALID_STRATEGIES)}")

    catalog, currency, rates_source, rates_label = load_rates(rates_path)
    norm_baseline = _check_not_deprecated(baseline_model, "baseline_model")
    if norm_baseline not in catalog:
        raise ValueError(f"Unknown baseline_model {baseline_model!r}")

    meta, shots = _load_episode_shots(input_path)
    total_shots = len(shots)

    routed_shots: list[dict[str, Any]] = []
    split_shots: list[dict[str, Any]] = []
    execution_units: list[dict[str, Any]] = []
    model_stats: dict[str, dict[str, Any]] = defaultdict(lambda: {
        "shot_count": 0,
        "execution_units": 0,
        "timeline_s": 0.0,
        "generate_s": 0.0,
        "expected_requests": 0.0,
        "expected_cost": Decimal("0"),
        "cap_cost": Decimal("0"),
    })

    total_expected_cost = Decimal("0")
    total_cap_cost = Decimal("0")
    total_timeline_s = 0.0
    total_generate_s = 0.0

    for idx, sh in enumerate(shots):
        shot_type, class_reason = classify_shot(sh, idx, total_shots)
        is_anchor = idx == 0 or idx == total_shots - 1 or (total_shots >= 8 and idx == int(total_shots * 0.75))
        model_key, candidates, route_reason = _select_model(shot_type, sh["duration_s"], strategy, is_anchor, sh)
        if commercial_safe_only:
            model_key, route_reason = _enforce_commercial_safe(
                model_key, shot_type, sh["duration_s"], strategy, route_reason, catalog
            )
        spec = catalog[model_key]
        rate = Decimal(str(spec["unit_price_per_s"]))
        retry = Decimal(str(spec["retry_factor"]))

        parts = split_duration_exact(sh["duration_s"], spec["max_duration_s"])
        was_split = len(parts) > 1
        sub_shots: list[dict[str, Any]] = []
        sub_cursor = sh["timeline_in_s"]
        shot_expected = Decimal("0")
        shot_cap = Decimal("0")

        for part_idx, part_dur in enumerate(parts, 1):
            unit_id = f"{sh['id']}.{part_idx}" if was_split else sh["id"]
            sub_in = round(sub_cursor, 6)
            sub_out = round(sub_cursor + part_dur, 6)
            sub_cursor = sub_out

            gen_s, trim_warning = _billable_gen_seconds(part_dur, spec)
            exp_reqs = float(Decimal(candidates) * retry)
            cap_reqs = max(candidates, math.ceil(exp_reqs * 1.25)) if spec["unit_price_per_s"] > 0 else 1
            unit_expected = rate * Decimal(str(gen_s)) * Decimal(candidates) * retry
            unit_cap = rate * Decimal(str(gen_s)) * Decimal(cap_reqs)

            shot_expected += unit_expected
            shot_cap += unit_cap
            total_expected_cost += unit_expected
            total_cap_cost += unit_cap
            total_timeline_s += part_dur
            total_generate_s += gen_s

            st = model_stats[model_key]
            st["execution_units"] += 1
            st["timeline_s"] += part_dur
            st["generate_s"] += gen_s
            st["expected_requests"] += exp_reqs
            st["expected_cost"] += unit_expected
            st["cap_cost"] += unit_cap

            idem_seed = f"{meta['project_id']}:{meta['episode_id']}:{strategy}:{unit_id}:{model_key}:{gen_s}"
            idem_key = "drk-" + hashlib.sha256(idem_seed.encode("utf-8")).hexdigest()[:16]

            sub_record = {
                "unit_id": unit_id,
                "parent_shot_id": sh["id"],
                "part_index": part_idx,
                "part_count": len(parts),
                "model": model_key,
                "official_model_id": spec["official_model_id"],
                "model_name": spec["name"],
                "license_tier": spec["license_tier"],
                "provenance_disclosure": spec["provenance_disclosure"],
                "timeline_in_s": sub_in,
                "timeline_out_s": sub_out,
                "duration_s": part_dur,
                "generate_s": round(gen_s, 3),
                "candidates": candidates,
                "retry_factor": spec["retry_factor"],
                "expected_requests": round(exp_reqs, 2),
                "cap_requests": cap_reqs,
                "unit_price_per_s": spec["unit_price_per_s"],
                "expected_cost": _money(unit_expected),
                "cap_cost": _money(unit_cap),
                "trim_warning": trim_warning,
                "resolution_note": spec.get("resolution_note"),
                "carry_exit_state_from": f"{sh['id']}.{part_idx - 1}" if part_idx > 1 else None,
                "idempotency_key": idem_key,
                "title": sh["title"],
                "prompt": sh["prompt"],
                "aspect_ratio": sh["aspect_ratio"],
                "shot_type": shot_type,
                "source_uri": sh["source_uri"],
            }
            sub_shots.append(sub_record)
            execution_units.append(sub_record)

        model_stats[model_key]["shot_count"] += 1

        if was_split:
            split_shots.append({
                "shot_id": sh["id"],
                "model": model_key,
                "official_model_id": spec["official_model_id"],
                "model_max_duration_s": spec["max_duration_s"],
                "original_duration_s": sh["duration_s"],
                "sub_durations_s": parts,
                "sum_sub_durations_s": round(sum(parts), 6),
                "exact_sum_verified": abs(sum(parts) - sh["duration_s"]) <= 1e-6,
                "sub_shot_ids": [s["unit_id"] for s in sub_shots],
                "handoff_note": "Extract accepted tail frame from each part and carry identity anchor into the next part.",
            })

        routed_shots.append({
            "shot_id": sh["id"],
            "title": sh["title"],
            "shot_type": shot_type,
            "shot_type_label_en": SHOT_TYPE_LABELS[shot_type][0],
            "shot_type_label_zh": SHOT_TYPE_LABELS[shot_type][1],
            "classification_reason": class_reason,
            "duration_s": sh["duration_s"],
            "model": model_key,
            "official_model_id": spec["official_model_id"],
            "model_name": spec["name"],
            "license_tier": spec["license_tier"],
            "provenance_disclosure": spec["provenance_disclosure"],
            "tier": spec["tier"],
            "routing_reason": route_reason,
            "was_split": was_split,
            "sub_shots": sub_shots,
            "expected_cost": _money(shot_expected),
            "cap_cost": _money(shot_cap),
        })

    # Compute transparent single-model baselines
    baselines = {
        key: _single_model_baseline(shots, key, catalog)
        for key in ("seedance-2.6", "happywan", "magi-2", "muse-video-2", "kling-4.5", "wan-3.0")
    }
    if norm_baseline not in baselines:
        baselines[norm_baseline] = _single_model_baseline(shots, norm_baseline, catalog)

    primary_baseline = baselines[norm_baseline]
    routed_expected = _money(total_expected_cost)
    routed_cap = _money(total_cap_cost)
    savings_amount = _money(Decimal(str(primary_baseline["expected_cost"])) - Decimal(str(routed_expected)))
    savings_pct = (
        round((savings_amount / primary_baseline["expected_cost"]) * 100.0, 2)
        if primary_baseline["expected_cost"] > 0 else 0.0
    )

    model_breakdown: list[dict[str, Any]] = []
    for mkey, st in sorted(model_stats.items(), key=lambda kv: (-float(kv[1]["expected_cost"]), kv[0])):
        spec = catalog[mkey]
        model_breakdown.append({
            "model": mkey,
            "official_model_id": spec["official_model_id"],
            "model_name": spec["name"],
            "license_tier": spec["license_tier"],
            "provenance_disclosure": spec["provenance_disclosure"],
            "tier": spec["tier"],
            "native_resolution": spec["native_resolution"],
            "unit_price_per_s": spec["unit_price_per_s"],
            "max_duration_s": spec["max_duration_s"],
            "shot_count": st["shot_count"],
            "execution_units": st["execution_units"],
            "timeline_s": round(st["timeline_s"], 3),
            "generate_s": round(st["generate_s"], 3),
            "expected_requests": round(st["expected_requests"], 2),
            "expected_cost": _money(st["expected_cost"]),
            "cap_cost": _money(st["cap_cost"]),
            "share_of_shots_pct": round((st["shot_count"] / total_shots) * 100.0, 1),
        })

    license_tiers_used = sorted({row["license_tier"] for row in model_breakdown})
    production_exports = _build_production_exports(
        meta,
        strategy,
        currency,
        catalog,
        execution_units,
        routed_expected,
        commercial_safe_only=commercial_safe_only,
        license_tiers_used=license_tiers_used,
    )

    return {
        "schema": "dramake.budget-plan.v1",
        "project_id": meta["project_id"],
        "episode_id": meta["episode_id"],
        "title": meta["title"],
        "strategy": strategy,
        "commercial_safe_only": commercial_safe_only,
        "allowed_license_tiers": list(COMMERCIAL_SAFE_LICENSE_TIERS if commercial_safe_only else VALID_LICENSE_TIERS),
        "currency": currency,
        "rates_source": rates_source,
        "rates_label": rates_label,
        "pricing_disclaimer": PRICING_DISCLAIMER_EN,
        "pricing_disclaimer_zh": PRICING_DISCLAIMER_ZH,
        "summary": {
            "original_shots": total_shots,
            "execution_units": len(execution_units),
            "split_shot_count": len(split_shots),
            "total_timeline_s": round(total_timeline_s, 3),
            "total_generate_s": round(total_generate_s, 3),
            "routed_expected_cost": routed_expected,
            "routed_cap_cost": routed_cap,
            "baseline_model": norm_baseline,
            "baseline_expected_cost": primary_baseline["expected_cost"],
            "savings_amount": savings_amount,
            "savings_pct": savings_pct,
            "commercial_safe_only": commercial_safe_only,
            "license_tiers_used": license_tiers_used,
        },
        "baselines": baselines,
        "model_breakdown": model_breakdown,
        "split_shots": split_shots,
        "routed_shots": routed_shots,
        "production_exports": production_exports,
    }


def _build_production_exports(
    meta: dict[str, Any],
    strategy: str,
    currency: str,
    catalog: dict[str, dict[str, Any]],
    units: list[dict[str, Any]],
    routed_expected: float,
    *,
    commercial_safe_only: bool = False,
    license_tiers_used: list[str] | None = None,
) -> dict[str, Any]:
    total_dur = round(max((u["timeline_out_s"] for u in units), default=0.0), 6)
    tiers_used = license_tiers_used if license_tiers_used is not None else sorted({u["license_tier"] for u in units})

    # 1. ClipForge-compatible shot-manifest v1.0 (uses aligned official model IDs + license_tier)
    clipforge_shots = []
    for u in units:
        spec = catalog[u["model"]]
        cf_shot: dict[str, Any] = {
            "id": u["unit_id"],
            "track_id": "v1",
            "title": u["title"],
            "media_kind": "image" if u["model"] == "local-static-stock" else "video",
            "source_uri": u["source_uri"],
            "source_in_s": 0.0,
            "source_out_s": u["duration_s"],
            "timeline_in_s": u["timeline_in_s"],
            "timeline_out_s": u["timeline_out_s"],
            "duration_s": u["duration_s"],
            "speed": 1.0,
            "transition_in": "cut",
            "transition_out": "cut",
            "prompt": u["prompt"],
            "model_route": spec.get("clipforge_model_id", spec["official_model_id"]),
            "model_preset": u["model"],
            "license_tier": spec["license_tier"],
            "provenance_disclosure": spec["provenance_disclosure"],
            "generate_s": u["generate_s"],
            "subtitles": [],
        }
        if spec.get("provider_model_ids"):
            cf_shot["provider_routes"] = spec["provider_model_ids"]
        clipforge_shots.append(cf_shot)
    clipforge = {
        "schema_version": "1.0",
        "source_tool": "dramake",
        "project_id": meta["project_id"],
        "title": meta["title"],
        "fps": meta["fps"],
        "aspect_ratio": meta["aspect_ratio"],
        "duration_s": total_dur,
        "tracks": [
            {
                "id": "v1",
                "kind": "video",
                "label": "Main Video",
                "event_count": len(clipforge_shots),
                "duration_s": total_dur,
            }
        ],
        "shots": clipforge_shots,
        "audio_events": [],
        "extensions": {
            "dramake": {
                "schema_profile": "budget-routed-handoff-v1",
                "strategy": strategy,
                "commercial_safe_only": commercial_safe_only,
                "license_tiers_used": tiers_used,
                "currency": currency,
                "estimated_reference_cost": routed_expected,
                "pricing_disclaimer": PRICING_DISCLAIMER_EN,
            }
        },
    }

    # 2. MuxGate batch routing manifest (aligned official model IDs + license_tier)
    muxgate_jobs = []
    for idx, u in enumerate(units, 1):
        spec = catalog[u["model"]]
        fb_list = [
            catalog[fb].get("muxgate_model_id", catalog[fb]["official_model_id"])
            for fb in spec["fallbacks"]
            if fb in catalog
            and (not commercial_safe_only or catalog[fb]["license_tier"] in COMMERCIAL_SAFE_LICENSE_TIERS)
        ]
        mg_job: dict[str, Any] = {
            "job_id": f"MG-{idx:03d}",
            "shot_id": u["unit_id"],
            "parent_shot_id": u["parent_shot_id"],
            "provider_model": spec.get("muxgate_model_id", spec["official_model_id"]),
            "model_preset": u["model"],
            "model_name": u["model_name"],
            "license_tier": spec["license_tier"],
            "provenance_disclosure": spec["provenance_disclosure"],
            "tier": spec["tier"],
            "execution_mode": "local_asset" if u["model"] == "local-static-stock" else "video_generation",
            "duration_s": u["duration_s"],
            "generate_s": u["generate_s"],
            "aspect_ratio": u["aspect_ratio"],
            "candidates": u["candidates"],
            "retry_factor": u["retry_factor"],
            "fallback_models": fb_list,
            "depends_on": [u["carry_exit_state_from"]] if u["carry_exit_state_from"] else [],
            "idempotency_key": u["idempotency_key"],
            "estimated_reference_cost": u["expected_cost"],
            "currency": currency,
        }
        if spec.get("provider_model_ids"):
            mg_job["provider_routes"] = spec["provider_model_ids"]
        muxgate_jobs.append(mg_job)
    muxgate = {
        "schema": "muxgate.batch.v1",
        "source_tool": "dramake",
        "project_id": meta["project_id"],
        "episode_id": meta["episode_id"],
        "strategy": strategy,
        "commercial_safe_only": commercial_safe_only,
        "license_tiers_used": tiers_used,
        "currency": currency,
        "pricing_disclaimer": PRICING_DISCLAIMER_EN,
        "jobs": muxgate_jobs,
    }

    # 3. NodeReel graph pipeline manifest (aligned official model IDs + license_tier)
    nr_nodes: list[dict[str, Any]] = [
        {
            "id": "input.episode",
            "kind": "episode_input",
            "label": meta["title"],
            "config": {
                "project_id": meta["project_id"],
                "episode_id": meta["episode_id"],
                "strategy": strategy,
                "commercial_safe_only": commercial_safe_only,
            },
        }
    ]
    nr_edges: list[dict[str, Any]] = []
    for u in units:
        spec = catalog[u["model"]]
        node_id = f"shot.{u['unit_id']}"
        nr_cfg: dict[str, Any] = {
            "model": spec.get("nodereel_model_id", spec["official_model_id"]),
            "model_preset": u["model"],
            "license_tier": spec["license_tier"],
            "provenance_disclosure": spec["provenance_disclosure"],
            "shot_type": u["shot_type"],
            "duration_s": u["duration_s"],
            "generate_s": u["generate_s"],
            "aspect_ratio": u["aspect_ratio"],
            "idempotency_key": u["idempotency_key"],
        }
        if spec.get("provider_model_ids"):
            nr_cfg["provider_routes"] = spec["provider_model_ids"]
        nr_nodes.append({
            "id": node_id,
            "kind": "local_plate" if u["model"] == "local-static-stock" else "video_gen",
            "label": f"{u['unit_id']} · {u['model_name']}",
            "config": nr_cfg,
        })
        if u["carry_exit_state_from"]:
            nr_edges.append({
                "from": f"shot.{u['carry_exit_state_from']}",
                "to": node_id,
                "port": "tail_frame",
            })
        else:
            nr_edges.append({"from": "input.episode", "to": node_id, "port": "brief"})
        nr_edges.append({"from": node_id, "to": "output.assemble", "port": "clip"})

    nr_nodes.append({
        "id": "output.assemble",
        "kind": "timeline_assemble",
        "label": "Episode Rough Cut Assembly",
        "config": {"duration_s": total_dur, "fps": meta["fps"], "aspect_ratio": meta["aspect_ratio"]},
    })
    nodereel = {
        "schema": "nodereel.pipeline.v1",
        "source_tool": "dramake",
        "project_id": meta["project_id"],
        "episode_id": meta["episode_id"],
        "commercial_safe_only": commercial_safe_only,
        "license_tiers_used": tiers_used,
        "pricing_disclaimer": PRICING_DISCLAIMER_EN,
        "nodes": nr_nodes,
        "edges": nr_edges,
    }

    return {
        "clipforge": clipforge,
        "muxgate": muxgate,
        "nodereel": nodereel,
    }


def render_budget_markdown(plan: dict[str, Any]) -> str:
    s = plan["summary"]
    safe_label = "ON (commercial-api & open-weights-apache2 only)" if plan.get("commercial_safe_only") else "OFF (all active tiers)"
    lines = [
        f"# Dramake Episode Budget & Model Routing · {plan['title']} ({plan['strategy']})",
        "",
        f"> **Pricing Notice**: {plan['pricing_disclaimer']}",
        f"> **费率说明**: {plan['pricing_disclaimer_zh']}",
        "",
        f"- **Rates source**: `{plan['rates_source']}` ({plan['rates_label']})",
        f"- **Commercial-safe license guard**: {safe_label}",
        f"- **License tiers used**: {', '.join(s.get('license_tiers_used', []))}",
        f"- **Shots**: {s['original_shots']} original → {s['execution_units']} execution units ({s['split_shot_count']} auto-split)",
        f"- **Total runtime / billable generation**: {s['total_timeline_s']:.2f}s / {s['total_generate_s']:.2f}s",
        f"- **Tiered routed cost (expected / cap)**: {s['routed_expected_cost']:.4f} / {s['routed_cap_cost']:.4f} {plan['currency']}",
        f"- **Single-model baseline ({s['baseline_model']})**: {s['baseline_expected_cost']:.4f} {plan['currency']}",
        f"- **Estimated savings vs single flagship**: {s['savings_amount']:.4f} {plan['currency']} ({s['savings_pct']:.2f}%)",
        "",
        "## Model Allocation (Configurable Reference Rates)",
        "",
        "| Model | Official ID | License Tier | Tier | Ref Rate / s | Shots | Units | Timeline s | Billable s | Expected Cost | Cap Cost |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in plan["model_breakdown"]:
        lines.append(
            f"| {row['model_name']} (`{row['model']}`) | `{row['official_model_id']}` | `{row['license_tier']}` | {row['tier']} | {row['unit_price_per_s']:.4f} {plan['currency']} | "
            f"{row['shot_count']} ({row['share_of_shots_pct']}%) | {row['execution_units']} | "
            f"{row['timeline_s']:.2f} | {row['generate_s']:.2f} | "
            f"{row['expected_cost']:.4f} | {row['cap_cost']:.4f} |"
        )
    if plan["split_shots"]:
        lines += ["", "## Auto-Split Over-Limit Shots", ""]
        for sp in plan["split_shots"]:
            parts_str = " + ".join(f"{d:g}s" for d in sp["sub_durations_s"])
            lines.append(
                f"- **{sp['shot_id']}** ({sp['original_duration_s']:g}s > `{sp['model']}` limit {sp['model_max_duration_s']:g}s): "
                f"{parts_str} = {sp['sum_sub_durations_s']:g}s ({', '.join(sp['sub_shot_ids'])})"
            )
    return "\n".join(lines) + "\n"


def write_production_bundle(plan: dict[str, Any], out_dir: Path) -> dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "budget_plan": out_dir / "budget-plan.json",
        "budget_summary_md": out_dir / "budget-summary.md",
        "clipforge_manifest": out_dir / "clipforge-manifest.json",
        "muxgate_jobs": out_dir / "muxgate-jobs.json",
        "nodereel_pipeline": out_dir / "nodereel-pipeline.json",
    }
    files["budget_plan"].write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    files["budget_summary_md"].write_text(render_budget_markdown(plan), encoding="utf-8")
    files["clipforge_manifest"].write_text(
        json.dumps(plan["production_exports"]["clipforge"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    files["muxgate_jobs"].write_text(
        json.dumps(plan["production_exports"]["muxgate"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    files["nodereel_pipeline"].write_text(
        json.dumps(plan["production_exports"]["nodereel"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return {k: str(v) for k, v in files.items()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_pos", nargs="?", type=Path, help="Episode shot-manifest.json, shot-plan.csv, or model-shots.json")
    parser.add_argument("--input", "-i", type=Path, help="Episode input file path")
    parser.add_argument("--strategy", choices=VALID_STRATEGIES, default="balanced", help="Routing strategy (default: balanced)")
    parser.add_argument("--rates", type=Path, help="Optional custom rates JSON overriding configurable reference prices")
    parser.add_argument("--baseline-model", default="seedance-2.6", help="Single-model comparison baseline (default: seedance-2.6)")
    parser.add_argument(
        "--commercial-safe-only",
        action="store_true",
        help="Route strictly to commercial-api or open-weights-apache2 models (excludes open-weights-community and local-owned routes).",
    )
    parser.add_argument("--output-json", help="Write full budget plan JSON to path (use '-' for stdout)")
    parser.add_argument("--output-bundle-dir", type=Path, help="Export ClipForge/MuxGate/NodeReel production bundle files into directory")
    args = parser.parse_args(argv)

    input_path = args.input or args.input_pos
    if input_path is None:
        parser.error("provide an episode JSON/CSV path positionally or via --input")

    try:
        plan = optimize_episode_budget(
            input_path,
            strategy=args.strategy,
            rates_path=args.rates,
            baseline_model=args.baseline_model,
            commercial_safe_only=args.commercial_safe_only,
        )
        bundle_files = write_production_bundle(plan, args.output_bundle_dir) if args.output_bundle_dir else {}
    except (OSError, ValueError) as exc:
        print(f"Budget router error: {exc}", file=sys.stderr)
        return 1

    if bundle_files:
        plan["written_files"] = bundle_files

    if args.output_json == "-":
        print(json.dumps(plan, indent=2, ensure_ascii=False))
    else:
        if args.output_json:
            out_path = Path(args.output_json)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(render_budget_markdown(plan), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
