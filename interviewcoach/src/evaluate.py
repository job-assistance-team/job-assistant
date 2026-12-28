from statistics import median

from formula import load, weighted_score
from scorer import check_point, score_answer

if __name__ == "__main__":
    questions = {q["id"]: q for q in load("questions.json")}
    answers = load("answers_final.json")

    humans = {"truth": [], "completeness": []}
    errors = {"truth": [], "completeness": []}

    for item in answers:
        q = questions[item["question_id"]]
        score = score_answer(q["question"], q["reference"], item["answer"])

        points = q["key_points"]
        checks = [check_point(q["question"], p, item["answer"]) for p in points]
        mentioned = [check.mentioned for check in checks]
        model_scores = {
            "truth": score.truth,
            "completeness": weighted_score(mentioned, q["weights"])
        }

        print(f"\n{item['answer'][:50]}")
        for name in errors:
            human = item[f"human_{name}"]
            model = model_scores[name]

            error = abs(human - model)
            humans[name].append(human)
            errors[name].append(error)
            print(f"    {name}: human {human}, model {model:.2f}, error {error:.2f}")
        print(f"    {score.feedback}")
        for point, check in zip(points, checks):
            print(f"    [{check.mentioned}] {point} | {check.quote}")

    for name in errors:
        mae = sum(errors[name]) / len(errors[name])
        guess = median(humans[name])
        baseline = sum(abs(h - guess) for h in humans[name]) / len(humans[name])
        print(f"\n{name}: MAE {mae:.2f}, baseline (always {guess}) {baseline:.2f}")
