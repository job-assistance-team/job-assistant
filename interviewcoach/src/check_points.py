from formula import load, weighted_score
from scorer import check_point

if __name__ == "__main__":
    questions = {q["id"]: q for q in load("questions.json")}
    same = 0
    total = 0
    errors = []

    for answer in load("answers_final.json"):
        q = questions[answer["question_id"]]
        print(f"\n{answer['answer'][:50]}")
        model_points = []

        for point, human in zip(q["key_points"], answer["human_points"]):
            check = check_point(q["question"], point, answer["answer"])
            model_points.append(check.mentioned)
            total += 1
            if check.mentioned == human:
                same += 1
            else:
                print(
                    f"    you {human}, Qwen {check.mentioned}: {point} | {check.quote}"
                )

        score = weighted_score(model_points, q["weights"])
        errors.append(abs(answer["human_completeness"] - score))

    accuracy = same / total
    print(f"\nAccuracy: {same} of {total} = {accuracy:.0%}")
    print(f"Completeness MAE with Qwen's points: {sum(errors) / len(errors):.2f}")
