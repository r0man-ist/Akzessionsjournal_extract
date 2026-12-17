"""Sliding-window rate limiter that survives restarts.

Every request's timestamp is written to a small JSON file, so stopping the
script (or the daily limit forcing a long pause) doesn't reset the counters.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)


class RateLimiter:
    def __init__(self, limits: list[tuple[int, float]], state_file: Path | str | None = None):
        """limits: list of (max_requests, window_seconds), e.g. [(10, 10), (400, 3600)]."""
        self.limits = sorted(limits, key=lambda x: x[1])
        self.max_window = max(w for _, w in limits)
        self.state_file = Path(state_file) if state_file else None
        self.stamps: list[float] = []
        if self.state_file and self.state_file.exists():
            try:
                self.stamps = sorted(json.loads(self.state_file.read_text()))
            except (ValueError, OSError):
                logger.warning("Could not read %s; starting with empty history.", self.state_file)
        self._prune(time.time())

    def _prune(self, now: float) -> None:
        cutoff = now - self.max_window
        self.stamps = [t for t in self.stamps if t > cutoff]

    def _save(self) -> None:
        if self.state_file:
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.state_file.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.stamps))
            tmp.replace(self.state_file)

    def wait_time(self, now: float | None = None) -> float:
        """Seconds until one more request fits in every window."""
        now = time.time() if now is None else now
        wait = 0.0
        for max_req, window in self.limits:
            in_window = [t for t in self.stamps if t > now - window]
            if len(in_window) >= max_req:
                # oldest request that has to drop out of the window
                oldest = in_window[len(in_window) - max_req]
                wait = max(wait, oldest + window - now)
        return wait

    def acquire(self) -> None:
        """Block until a request is allowed, then record it."""
        while True:
            now = time.time()
            self._prune(now)
            wait = self.wait_time(now)
            if wait <= 0:
                break
            if wait > 60:
                logger.info(
                    "Rate limit reached; sleeping %.0f min (until %s).",
                    wait / 60,
                    time.strftime("%Y-%m-%d %H:%M", time.localtime(now + wait)),
                )
            time.sleep(wait + 0.05)
        self.stamps.append(time.time())
        self._save()

    def penalize(self, seconds: float) -> None:
        """Server said 429: don't send anything for `seconds`."""
        logger.warning("Server rate-limited us; backing off %.0fs.", seconds)
        time.sleep(seconds)