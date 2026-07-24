from __future__ import annotations

import random
import time
from functools import wraps
from typing import Callable, TypeVar

T = TypeVar("T")


def retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
    backoff_factor: float = 2.0,
    jitter: bool = True,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Exponential backoff retry decorator."""

    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            delay = base_delay
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    last_exc = e
                    if attempt == max_attempts:
                        break
                    sleep = delay + (random.uniform(0, delay) * 0.1 if jitter else 0)
                    time.sleep(sleep)
                    delay = min(delay * backoff_factor, max_delay)
            raise last_exc  # type: ignore

        return wrapper

    return decorator
