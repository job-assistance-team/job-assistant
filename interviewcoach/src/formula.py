import json
from pathlib import Path

ROOT = Path(__file__).parent.parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def weighted_score(mentioned, weights):
    covered = sum(w for m, w in zip(mentioned, weights) if m)
    total = sum(weights)

    return 5 * covered / total


if __name__ == "__main__":
    questions = {q["id"]: q for q in load("questions.json")}
    errors = []

    for answer in load("answers_test.json"):
        weights = questions[answer["question_id"]]["weights"]
        score = weighted_score(answer["human_points"], weights)
        human = answer["human_completeness"]
        errors.append(abs(human - score))
        print(f"human {human}, formula {score:.2f} | {answer['answer'][:40]}")

    print(f"MAE {sum(errors) / len(errors):.2f}")
