# Generated from solutions/04_rate_limits_and_retry_after.ipynb. Do not edit.

from datetime import timezone
from email.utils import parsedate_to_datetime
import math
import time
from integrations_course.checkpoints import retries as retry

def parse_retry_after(value, *, now):
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Invalid Retry-After")
    value = value.strip()
    if value.isascii() and value.isdigit():
        if len(value) > 10:
            raise ValueError(
                "Retry-After exceeds this exercise's supported numeric range"
            )
        return float(int(value))
    try:
        date = parsedate_to_datetime(value)
        if date.tzinfo is None:
            # RFC 9110 obsolete forms (asctime, -0000) carry no zone and mean GMT.
            date = date.replace(tzinfo=timezone.utc)
        delay = date.timestamp() - now
        if not math.isfinite(delay):
            raise ValueError()
        return max(0.0, delay)
    except (ValueError, TypeError, OverflowError):
        raise ValueError("Invalid Retry-After date") from None

def call_with_hints(send, *, wall_clock=time.time, **options):
    """The existing R03 loop owns attempts and sleeps; only hint parsing is added."""
    return retry.call_with_retry(
        send,
        hint_delay=lambda response: parse_retry_after(
            response.headers["Retry-After"], now=wall_clock()
        ),
        **options,
    )
