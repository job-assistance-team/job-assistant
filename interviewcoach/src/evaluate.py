import json
from pathlib import Path

from scorer import score_answer

ROOT = Path(__file__).parent.parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

if __name__ == "__main__":
    questions = {q["id"]: q for q in load("questions.json")}
    answers = load("answers_test.json")

    errors = []
    for item in answers:
        q = questions[item["question_id"]]
        score = score_answer(q["question"], q["reference"], item["answer"])

        human = item["human_score"]
        model = score.correctness
        error = abs(human - model)
        errors.append(error)

        print(f"human {human}, model {model}, error {error} | item {item['answer'][:50]}")
        print(f"    SAID: {score.candidate_said}")
        print(f"    {score.feedback}")

    mae = sum(errors) / len(errors)
    print(f"\nMAE: {mae:.2f}")