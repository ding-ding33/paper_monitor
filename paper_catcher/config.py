import os
from dataclasses import dataclass


def _parse_csv_env(name: str, default: tuple[str, ...]) -> tuple[str, ...]:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return tuple(x.strip().lower() for x in raw.split(",") if x.strip())


def _parse_int_env(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _parse_bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name, "").strip().lower()
    if not raw:
        return default
    return raw in ("1", "true", "yes", "on")


def _keyword_defaults() -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    profile = os.getenv("KEYWORD_PROFILE", "rgbt_strict").strip().lower()
    if profile == "rgbt_balanced":
        must = ("tracking",)
        boost = (
            "rgbt",
            "rgb-t",
            "thermal",
            "infrared",
            "multimodal",
            "multi-modal",
            "cross-modal",
            "fusion",
            "transformer",
            "language-guided",
            "vision-language",
        )
        exclude = ("medical", "music", "speech")
        return must, boost, exclude

    # Default to strict RGBT tracking orientation.
    must = ("tracking",)
    boost = (
        "rgbt",
        "rgb-t",
        "thermal",
        "infrared",
        "visible-infrared",
        "multi-modal tracking",
        "cross-modal tracking",
        "fusion tracking",
        "gtot",
        "rgbt234",
        "lasher",
        "vtuav",
    )
    exclude = ("medical", "music", "speech", "audio", "asr")
    return must, boost, exclude


_MUST_DEFAULT, _BOOST_DEFAULT, _EXCLUDE_DEFAULT = _keyword_defaults()


@dataclass(frozen=True)
class Config:
    arxiv_categories: tuple[str, ...] = _parse_csv_env("ARXIV_CATEGORIES", ("cs.cv", "cs.lg"))
    fetch_max_results: int = _parse_int_env("FETCH_MAX_RESULTS", 120)
    fetch_window_hours: int = _parse_int_env("FETCH_WINDOW_HOURS", 32)
    research_focus: str = os.getenv(
        "RESEARCH_FOCUS",
        "RGBT multi-modal tracking, computer vision multimodal learning",
    )

    # Rule-based prefilter (zero-token stage)
    must_keywords: tuple[str, ...] = _parse_csv_env("MUST_KEYWORDS", _MUST_DEFAULT)
    boost_keywords: tuple[str, ...] = _parse_csv_env("BOOST_KEYWORDS", _BOOST_DEFAULT)
    exclude_keywords: tuple[str, ...] = _parse_csv_env("EXCLUDE_KEYWORDS", _EXCLUDE_DEFAULT)

    prefilter_keep_top_n: int = _parse_int_env("PREFILTER_KEEP_TOP_N", 30)
    recommend_score_threshold: int = _parse_int_env("RECOMMEND_SCORE_THRESHOLD", 70)
    high_score_threshold: int = _parse_int_env("HIGH_SCORE_THRESHOLD", 85)

    # LLM budget guardrail
    daily_max_llm_calls: int = _parse_int_env("DAILY_MAX_LLM_CALLS", 50)
    summary_word_limit: int = _parse_int_env("SUMMARY_WORD_LIMIT", 110)

    # DeepSeek via OpenAI SDK compatible endpoint
    deepseek_base_url: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    deepseek_model: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")

    # SMTP settings
    smtp_host: str = os.getenv("SMTP_HOST", "")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_user: str = os.getenv("SMTP_USER", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    smtp_use_tls: bool = _parse_bool_env("SMTP_USE_TLS", True)
    email_from: str = os.getenv("EMAIL_FROM", "")
    email_to: tuple[str, ...] = tuple(
        email.strip() for email in os.getenv("EMAIL_TO", "").split(",") if email.strip()
    )


CFG = Config()
