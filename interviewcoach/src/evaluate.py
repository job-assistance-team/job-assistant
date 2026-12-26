import json
from pathlib import Path
from statistics import median

from scorer import check_point, completeness_score, score_answer

ROOT = Path(__file__).parent.parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


if __name__ == "__main__":
    questions = {q["id"]: q for q in load("questions.json")}
    answers = load("answers_test.json")

    humans = {"truth": [], "completeness": []}
    errors = {"truth": [], "completeness": []}

    for item in answers:
        q = questions[item["question_id"]]
        score = score_answer(q["question"], q["reference"], item["answer"])

        points = q["key_points"]
        checks = [check_point(q["question"], p, item["answer"]) for p in points]
        model_scores = {
            "truth": score.truth,
            "completeness": completeness_score(checks)
        }

        print(f"\n{item['answer'][:50]}")
        for name in errors:
            human = item[f"human_{name}"]
            model = model_scores[name]

            error = abs(human - model)
            humans[name].append(human)
            errors[name].append(error)
            print(f"    {name}: human {human}, model {model}, error {error}")
        print(f"    {score.feedback}")
        for point, check in zip(points, checks):
            print(f"    [{check.mentioned}] {point} | {check.quote}")

    for name in errors:
        mae = sum(errors[name]) / len(errors[name])
        guess = median(humans[name])
        baseline = sum(abs(h - guess) for h in humans[name]) / len(humans[name])
        print(f"\n{name}: MAE {mae:.2f}, baseline (always {guess}) {baseline:.2f}")
