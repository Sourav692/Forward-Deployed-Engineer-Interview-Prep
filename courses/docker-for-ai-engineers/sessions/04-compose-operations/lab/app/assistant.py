"""Keyword matching checkpoint; this application does not call a model."""

from pathlib import Path
import re


def load_document(path):
    return [line.strip() for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def answer_question(question, facts):
    stop_words = {"what", "is", "are", "a", "the", "how", "does"}
    words = set(re.findall(r"\w+", question.lower())) - stop_words
    best, score = "No matching information found.", 0
    for fact in facts:
        overlap = len(words & set(re.findall(r"\w+", fact.lower())))
        if overlap > score:
            best, score = fact, overlap
    return best


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--question", required=True)
    parser.add_argument("--document", default="fixtures/knowledge.txt")
    args = parser.parse_args()
    print(f"Question: {args.question}")
    print(f"Answer: {answer_question(args.question, load_document(args.document))}")


if __name__ == "__main__":
    main()
