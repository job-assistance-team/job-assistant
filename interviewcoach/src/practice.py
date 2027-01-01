import random

from formula import load, weighted_score
from scorer import check_point, score_answer

if __name__ == "__main__":
    questions = [q for q in load("questions.json") if "key_points" in q]
    q = random.choice(questions)

    print(q["question"])
    answer = input("\nYour answer: ")
    print("\nChecking...")

    score = score_answer(q["question"], q["reference"], answer)
    checks = [check_point(q["question"], p, answer) for p in q["key_points"]]

    mentioned = [check.mentioned for check in checks]
    completeness = weighted_score(mentioned, q["weights"])
    missed = []
    for point, ok in zip(q["key_points"], mentioned):
        if not ok:
            missed.append(point)

    print(f"\nTruth: {score.truth}/5")
    print(f"Completeness: {completeness:.1f}/5")
    print("You missed:")
    for point in missed:
        print(f"- {point}")
    print(f"\nFeedback: {score.feedback}")
