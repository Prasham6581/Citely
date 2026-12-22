"""Compare two rankers on the same questions. Page 0 means no supporting page."""
import argparse
import csv
from pathlib import Path
from search import Index

HERE = Path(__file__).resolve().parent


def evaluate(index, questions, method, threshold):
    labeled = correct = absent = rejected = 0
    mistakes = []
    for row in questions:
        expected = int(row["page"])
        hits = index.rank(row["question"], method, threshold)
        predicted = hits[0]["page"] if hits else 0
        if expected == 0:
            absent += 1
            rejected += predicted == 0
        else:
            labeled += 1
            correct += predicted == expected
        if expected != predicted:
            mistakes.append((row["question"], expected, predicted))
    print(f"{method} | first page correct {correct}/{labeled} | correctly declined {rejected}/{absent}")
    for question, expected, predicted in mistakes:
        print(f"  {question}  expected {expected}, got {predicted}")
    return correct, rejected


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--notes", type=Path, default=HERE / "sample.txt")
    parser.add_argument("--questions", type=Path, default=HERE / "questions.csv")
    parser.add_argument("--threshold", type=float, default=0.50)
    args = parser.parse_args()
    if not 0 <= args.threshold <= 1:
        parser.error("Threshold must be between 0 and 1.")
    text = args.notes.read_text(encoding="utf-8").replace("\n---\n", "\f")
    index = Index(text.split("\f"))
    with args.questions.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    for method in ("overlap", "bm25"):
        evaluate(index, rows, method, args.threshold)
