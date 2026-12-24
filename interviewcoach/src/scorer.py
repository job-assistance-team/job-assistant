import json
from pathlib import Path

import ollama
from pydantic import BaseModel, Field


class Score(BaseModel):
    candidate_said: str
    feedback: str
    correctness: int = Field(ge=0, le=5)
    depth: int = Field(ge=0, le=5)


SYSTEM_PROMPT = """You grade answers from a Java interview.
Compare the candidate's answer with the reference answer.
Trust the reference, not your own memory.

First, in candidate_said, list only the claims the candidate made. Do not add 
anything from the reference.
Then write one or two sentences of feedback based only on those claims.
Then give two scores from 0 to 5.

correctness:
0 = completely wrong, off topic, or no answer
1 = mostly wrong, with one small correct detail
2 = more wrong than right
3 = about half of the reference is covered, no serious mistakes
4 = correct, with a small gap or mistake
5 = fully correct
If your feedback says the answer is wrong, correctness must be 0 or 1.

depth: 0 = no explanation, 3 = basic explanation, 5 = covers all key points of the 
reference."""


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
