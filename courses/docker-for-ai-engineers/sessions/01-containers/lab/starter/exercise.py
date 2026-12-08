"""Complete the JSON object and question contract without changing the server."""
import json


def parse_question(body):
    """Runnable checkpoint; empty and non-object JSON are intentionally mishandled."""
    data = json.loads(body)
    return data.get("question", "")
