#!/usr/bin/env python3
"""Daily Solana research formula (V6 dual-mode CALM/STORM + circuit breaker):
writes the workflow text to /output/entry.txt. No network access needed."""

import os

MAX_ENTRY_CHARS = 600


def output_dir() -> str:
    """Output directory, overridable via MAKEFUN_OUTPUT_DIR (default /output)."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def validate_text(text: str) -> None:
    """Entry text must be non-empty and fit the 600-char entry limit."""
    if not 1 <= len(text) <= MAX_ENTRY_CHARS:
        raise ValueError(
            f"entry text must be 1-{MAX_ENTRY_CHARS} chars, got {len(text)}"
        )


def write_entry(text: str, directory: str) -> str:
    """Write the entry text to <directory>/entry.txt; returns the path."""
    validate_text(text)
    try:
        os.makedirs(directory, exist_ok=True)
        path = os.path.join(directory, "entry.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError as exc:
        raise SystemExit(f"failed to write entry: {exc}") from exc
    return path


TEXT = (
    "1) 06:00 UTC mode check: CoinGecko SOL 24h move + Birdeye DEX volume "
    "vs 7d avg. "
    "2) CALM if |move|<3% and volume<1.5x: poll 4h, Haiku writes one 18:00 "
    "UTC digest to Slack #sol-daily, no alerts, cap $2/day. "
    "3) STORM if |move|>=3% or volume>=1.5x: poll 5min, Sonnet scores "
    "0-10, alert >=8% move or 3x volume via PagerDuty + Telegram, "
    "SHA256 dedup 1h. "
    "4) Circuit breaker: after first page, freeze repeats 2h; one "
    "escalation to on-call lead. "
    "5) 429 backoff 2^n s x3; stale >30min flags STALE and pages; missing "
    "data retries then fails loud; mode re-checked each poll, flips "
    "mid-day on breach."
)


def main() -> None:
    write_entry(TEXT, output_dir())


if __name__ == "__main__":
    main()
