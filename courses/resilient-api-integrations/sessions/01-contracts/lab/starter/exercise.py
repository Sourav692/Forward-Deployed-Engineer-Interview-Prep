"""Classify a result before scheduling any retry."""


def classify(
    *, status=None, signal=None, method="GET", replay_safe=False, auth_reason=None
):
    return {"retry": False, "action": "return", "error": None}
