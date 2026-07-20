"""Simple process-local rate limiter for Gemini API calls."""
import threading
import time


class RateLimiter:
    """Throttle calls to a fixed minimum interval."""

    def __init__(self, calls_per_minute: int = 12) -> None:
        self.interval = 60.0 / max(calls_per_minute, 1)
        self._lock = threading.Lock()
        self._last_call = 0.0

    def wait(self) -> None:
        """Block until the next call is allowed."""
        with self._lock:
            elapsed = time.monotonic() - self._last_call
            if elapsed < self.interval:
                time.sleep(self.interval - elapsed)
            self._last_call = time.monotonic()


gemini_rate_limiter = RateLimiter()

