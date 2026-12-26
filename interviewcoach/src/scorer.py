import json
from pathlib import Path

import ollama
from pydantic import BaseModel, Field


class Score(BaseModel):
    candidate_said: str
    feedback: str
    truth: int = Field(ge=0, le=5)
    completeness: int = Field(ge=0, le=5)


SYSTEM_PROMPT = """You grade answers from a Java interview.
Compare the candidate's answer with the reference answer.
Trust the reference, not your own memory.

First, in candidate_said, list only the claims the candidate made.
Do not add anything from the reference.
Then write one or two sentences of feedback based only on those claims.
Then give two separate scores from 0 to 5.

truth: is what the candidate said true? Ignore what is missing.
0 = all wrong, or says nothing real
1 = almost all wrong
2 = more wrong than right
3 = mostly true, one real mistake
4 = one tiny mistake
5 = everything is true

completeness: how much of the reference did the candidate cover?
0 = nothing
1 = only touches the topic
2 = one main point
3 = about half
4 = one small point missing
5 = all the main points

A short answer can have high truth and low completeness."""


def score_answer(question, reference, answer):
    response = ollama.chat(
        model="qwen3:4b-instruct",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Question: {question}\nReference: {reference}\nAnswer: "
                           f"{answer}",
            },
        ],
        format=Score.model_json_schema(),
        options={"temperature": 0},
    )
    return Score.model_validate_json(response.message.content)


class PointCheck(BaseModel):
    quote: str
    mentioned: bool


POINT_PROMPT = """You check one key point in an interview answer.
In quote, copy the words from the answer that expresses the key point.
If there are none, leave quote empty.
Then set mentioned to true only if the answer expresses the key point.
Different words with the same meaning are fine.
"""


def check_point(question, point, answer):
    response = ollama.chat(
        model="qwen3:4b-instruct",
        messages=[
            {"role": "system", "content": POINT_PROMPT},
            {
                "role": "user",
                "content": f"Question: {question}\nKey point: {point}\n"
                           f"Answer: {answer}",
            },
        ],
        format=PointCheck.model_json_schema(),
        options={"temperature": 0}
    )
    return PointCheck.model_validate_json(response.message.content)

def completeness_score(checks):
    covered = sum(check.mentioned for check in checks)
    return 5 * covered / len(checks)


if __name__ == "__main__":
    path = Path(__file__).parent.parent / "questions.json"
    questions = json.loads(path.read_text(encoding="utf-8"))

    example_question = questions[1]
    example_answers = [
        # good: explains both kinds
        (
            "Type casting is converting a value from one type to another. "
            "Widening, like int to long, is automatic. "
            "Narrowing, like double to int, needs an explicit cast and can lose data."
        ),
        # half right: only one kind
        (
            "It is when Java automatically converts a smaller type to a bigger one, "
            "like int to long."
        ),
        # wrong
        "Type casting is when you create a new object from a class.",
    ]

    for answer in example_answers:
        score = score_answer(
            example_question["question"],
            example_question["reference"],
            answer,
        )
        print(score)
