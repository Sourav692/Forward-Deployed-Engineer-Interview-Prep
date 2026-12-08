"""A decoded JSON value must satisfy the question contract before access."""
import json


def parse_question(body):
    if not isinstance(body, bytes) or not 0 < len(body) <= 4096:
        raise ValueError("Request must contain 1 through 4096 bytes")
    try:
        data = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("Invalid UTF-8 JSON") from error
    if not isinstance(data, dict):
        raise ValueError("JSON must be an object")
    question = data.get("question")
    if not isinstance(question, str) or not question.strip():
        raise ValueError("A nonempty question is required")
    return question
