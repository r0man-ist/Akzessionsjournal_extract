"""Shared rate limiting for all LLM calls.

- a fixed gap before every request
- reads the daily quota from a response header and pauses until it resets
- waits out 429s itself; after too many in a row it raises RateLimitExhausted,
  which the scripts let through so the run stops without logging a fake result
"""
from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta, timezone

from openai import OpenAI, RateLimitError

logger = logging.getLogger(__name__)


class RateLimitExhausted(RuntimeError):
    """Stop the run; nothing is written for the current item, so a rerun retries it."""


def seconds_until_utc_midnight() -> float:
    now = datetime.now(timezone.utc)
    tomorrow = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return (tomorrow - now).total_seconds()


class Throttle:
    """Fixed gap between requests, plus long pauses when the server says so."""

    def __init__(
        self,
        interval: float,
        daily_header: str = "x-ratelimit-remaining-day",
        reset_buffer: float = 300,
        backoff: float = 60,
        max_rate_limit_hits: int = 5,
    ):
        self.interval = interval
        self.daily_header = daily_header
        self.reset_buffer = reset_buffer
        self.backoff = backoff
        self.max_rate_limit_hits = max_rate_limit_hits
        self.next_ok = 0.0
        self.warned_no_header = False

    def wait(self) -> None:
        delay = self.next_ok - time.time()
        if delay > 60:
            logger.info(
                "Pausing %.0f min (until %s).",
                delay / 60,
                time.strftime("%Y-%m-%d %H:%M", time.localtime(self.next_ok)),
            )
        if delay > 0:
            time.sleep(delay)
        self.next_ok = time.time() + self.interval

    def pause(self, seconds: float) -> None:
        self.next_ok = max(self.next_ok, time.time() + seconds)

    def check_headers(self, headers) -> None:
        """Pause until the daily quota resets once the header reaches 0."""
        remaining = headers.get(self.daily_header)
        if remaining is None:
            if not self.warned_no_header:
                logger.warning(
                    "No %s header in the response; the daily limit is not being checked.",
                    self.daily_header,
                )
                self.warned_no_header = True
            return
        logger.info("Daily requests left: %s", remaining)
        if int(remaining) <= 0:
            reset = headers.get("ratelimit-reset")
            seconds = float(reset) if reset else seconds_until_utc_midnight()
            logger.info("Daily quota used up.")
            self.pause(seconds + self.reset_buffer)

    def retry_after(self, err: RateLimitError) -> float:
        try:
            return float(err.response.headers.get("retry-after"))
        except (TypeError, ValueError, AttributeError):
            return self.backoff


def throttled_create(client: OpenAI, throttle: Throttle, **kwargs):
    """Drop-in for client.chat.completions.create(**kwargs) that respects the limits.

    429s are waited out here and don't reach the caller, unless they keep
    coming: then RateLimitExhausted is raised.
    """
    hits = 0
    while True:
        throttle.wait()
        try:
            raw = client.chat.completions.with_raw_response.create(**kwargs)
        except RateLimitError as e:
            hits += 1
            if hits > throttle.max_rate_limit_hits:
                raise RateLimitExhausted(
                    f"Still rate-limited after {throttle.max_rate_limit_hits} back-offs: {e}"
                ) from e
            logger.warning("Server rate-limited us (429).")
            throttle.check_headers(e.response.headers)  # daily quota gone? pause until reset
            throttle.pause(throttle.retry_after(e))
            continue
        throttle.check_headers(raw.headers)
        return raw.parse()