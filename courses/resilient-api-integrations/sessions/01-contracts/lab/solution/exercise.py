"""An explicit local policy, not a universal classification of every service."""


def classify(
    *, status=None, signal=None, method="GET", replay_safe=False, auth_reason=None
):
    if not isinstance(method, str) or not method.strip():
        raise ValueError("Method is required")
    method = method.strip().upper()
    safe = method in {"GET", "HEAD", "OPTIONS"} or replay_safe is True

    def result(retry, action, error):
        return {"retry": retry, "action": action, "error": error}

    if signal in {"invalid_json", "schema"}:
        return result(False, "reject_response", "LegacyBadResponse")
    if signal in {"connect_timeout", "read_timeout"}:
        return (
            result(True, "bounded_retry", "LegacyTimeout")
            if safe
            else result(False, "reconcile", "UnsafeWrite")
        )
    if signal == "connect_error":
        return result(False, "investigate_transport", "LegacyUnavailable")
    if signal is not None:
        raise ValueError("Unknown signal")
    if (
        not isinstance(status, int)
        or isinstance(status, bool)
        or not 100 <= status <= 599
    ):
        raise ValueError("Invalid status")
    if 200 <= status < 300:
        return result(False, "return", None)
    if status == 401:
        return result(
            False,
            "renew_credentials" if auth_reason == "expired" else "replace_credentials",
            "LegacyAuthentication",
        )
    if status == 403:
        return result(False, "request_permission", "LegacyPermissionDenied")
    if status == 404:
        return result(False, "check_route_or_id", "LegacyNotFound")
    if status == 409:
        return result(False, "reconcile_conflict", "LegacyConflict")
    if status in {408, 429, 502, 503, 504}:
        if not safe:
            return result(False, "reconcile", "UnsafeWrite")
        return result(
            True,
            "honor_hint_or_backoff" if status == 429 else "bounded_retry",
            "LegacyRateLimited" if status == 429 else "LegacyUnavailable",
        )
    return result(
        False,
        "fix_request" if status < 500 else "investigate_service",
        "LegacyBadResponse" if status < 500 else "LegacyUnavailable",
    )
