# Experiment notes

## 2026-12-23: scorer prompt

Model: qwen3:4b-instruct, temperature 0
Question: What is type casting in Java?

| Answer | Expected | Prompt v1 | Prompt v2 |
|---|---|---|---|
| good | 5 | 5 | 5 |
| half right | 3 | 3 | 4 |
| wrong | 0 | 3 | 1 |
| Average error (MAE) | | 1.00 | 0.67 |

- v1: the prompt describes only scores 0, 3 and 5.
- v2: the prompt describes every score from 0 to 5.

What I noticed:
- With v1, Qwen wrote "fundamentally incorrect" but still gave 3.
- With v2, the wrong answer dropped to 1, but the half-right one went up to 4.
- Only 3 answers, so this is not proof yet.

## 2026-12-23: first evaluation on my test set

Model: qwen3:4b-instruct, temperature 0, prompt v2
Data: 8 answers to 3 questions, scored by me before Qwen

| # | Answer | Human | Qwen | Error |
|---|---|---|---|---|
| 1 | Abstract class needs an abstract method | 0 | 1 | 1 |
| 2 | Not sure, but it is not a problem | 4 | 3 | 1 |
| 3 | It is casting the types | 1 | 2 | 1 |
| 4 | Widening and narrowing, with examples | 5 | 5 | 0 |
| 5 | Java itself converts int to Integer | 2 | 1 | 1 |
| 6 | Never seen const | 2 | 4 | 2 |
| 7 | final means it is final | 0 | 5 | 5 |
| 8 | const is just a reserved word | 3 | 4 | 1 |

- MAE, Qwen: 1.50
- MAE, baseline (always answer 2): 1.38

What I noticed:
- Qwen does not beat the baseline yet.
- Answer 7 is the biggest mistake: Qwen gave credit for things the candidate never said.
- Idea (v3): Qwen first writes down what the candidate said, then scores.

## 2026-12-24: candidate_said field (v3)

Model: qwen3:4b-instruct, temperature 0
Data: the same 8 answers, my scores not changed

Problem: Qwen gave credit for things that only the reference says.
Change: Qwen first writes what the candidate said (`candidate_said`), then feedback, then scores.

| # | Answer | Human | v2 | v3 | Error v2 | Error v3 |
|---|---|---|---|---|---|---|
| 1 | Abstract class needs an abstract method | 0 | 1 | 1 | 1 | 1 |
| 2 | Not sure, but it is not a problem | 4 | 3 | 3 | 1 | 1 |
| 3 | It is casting the types | 1 | 2 | 1 | 1 | 0 |
| 4 | Widening and narrowing, with examples | 5 | 5 | 4 | 0 | 1 |
| 5 | Java itself converts int to Integer | 2 | 1 | 1 | 1 | 1 |
| 6 | Never seen const | 2 | 4 | 1 | 2 | 1 |
| 7 | final means it is final | 0 | 5 | 1 | 5 | 1 |
| 8 | const is just a reserved word | 3 | 4 | 5 | 1 | 2 |
| | **MAE** | | | | **1.50** | **1.00** |

Baseline (always answer 2): MAE 1.38

What I noticed:
- v3 beats the baseline, v2 did not.
- Most of the gain comes from answer 7 (error 5 -> 1).
- Answers 4 and 8 got slightly worse.
- `candidate_said` was an almost exact copy of the answer every time, with nothing added from the reference.
- The feedback still has mistakes. Answer 4: it says byte to short is not standard widening, but it is. Answer 6: it says the candidate called const a reserved word, but they did not.
- v3 was designed after seeing these 8 answers, so it must be tested on new ones.

Next: 2 new questions with 8 new answers in `answers_test.json`.

## 2026-12-25: v3 on the test set

Data: 9 new answers to 2 new questions, scored by me before Qwen

| | Old answers | Test set |
|---|---|---|
| Qwen v3, MAE | 1.00 | 1.44 |
| Baseline (always 2), MAE | 1.38 | 1.89 |

Human: 4, 4, 1, 0, 5, 2, 4, 0, 5
Qwen:  2, 4, 4, 1, 2, 1, 2, 0, 4

- v3 beats the baseline, but is worse than on the old answers.
- Wrong answers got low scores (1 and 0).
- Biggest errors (3 points): a short true answer, and a full answer.
- Idea (v4): separate "is it true?" from "is it complete?".
- Only 9 answers, so this is a first signal.

## 2026-12-25: separate truth and completeness (v4)

Data: the same 9 answers from answers_test.json, now used as validation data.
I added the truth and completeness scores after seeing the v3 results.

| | Qwen v4, MAE | Baseline (median), MAE |
|---|---|---|
| truth | 1.11 | 1.78 |
| completeness | 1.22 | 1.89 |

Truth, human:        4, 5, 3, 0, 5, 1, 5, 0, 5
Truth, Qwen:         3, 5, 4, 1, 2, 2, 2, 0, 5
Completeness, human: 3, 4, 0, 0, 5, 1, 4, 0, 5
Completeness, Qwen:  2, 4, 2, 2, 3, 2, 2, 0, 4

- v4 beats the baseline on both scores.
- Not directly comparable with v3 (1.44), because the scores are different.
- Qwen still lowers truth when something is missing.
- Qwen gives completeness 2 even when nothing is covered.
- Idea (v5): split the reference into key points and let the code count them.

## 2026-12-26: key points for completeness (v5)

Data: the same 9 answers (validation data). Qwen answers yes/no for each
key point, and Python calculates 5 * covered / total.

| | v4, MAE | v5, MAE | Baseline, MAE |
|---|---|---|---|
| truth | 1.11 | 1.11 | 1.78 |
| completeness | 1.22 | 1.15 | 1.89 |

Completeness, human: 3, 4, 0, 0, 5, 1, 4, 0, 5
Completeness, v5:    3.3, 3.3, 1.7, 0, 3.3, 0, 1, 0, 3

- Only a small improvement, could be luck with 9 answers.
- Most yes/no answers are right. "More concise" was missed twice.
- My scores are an overall impression, the code counts points equally.
- Question 4 has two ideas in one key point.

## 2026-12-27: Qwen's point checks vs my labels

- Accuracy: 38 of 40 = 95% (always "no" = 62%).
- Both mistakes: "more concise" not accepted as "replaces manual checks and updates with one line".
- Completeness MAE with weights: 0.90 with my points, 1.04 with Qwen's points.
- Probably too optimistic: the labels were drafted by Claude, which had seen Qwen's earlier answers.

## 2026-12-28: weighted formula in evaluate.py

Data: the same 9 answers (validation data).
Weights: 2 = must say it, 1 = nice extra. Chosen by meaning, not by fitting the scores.

| | v5, equal weights | v5, weighted | Baseline |
|---|---|---|---|
| completeness, MAE | 1.15 | 1.04 | 1.89 |
| truth, MAE | 1.11 | 1.11 | 1.78 |

- Small improvement, could be luck with 9 answers.
- Biggest truth errors: two answers, I gave 5, Qwen gave 2.
- Qwen lowers truth for missing content and contradicts itself.
- Idea: check every claim separately, let the code compute truth.

## Scoring rule for new answers (completeness)

- 5 = all the must-have points
- 3 = about half of them
- 0 = none
- Extras can't replace a missing must-have point.
- I score new answers before I see any result from Qwen or the formula.

## 2026-12-28: final test on new questions

Data: 10 new answers to questions 6 and 7. I labelled and committed them before Qwen saw them.
Prompts, weights and formula were not changed.

| | Scorer | Baseline |
|---|---|---|
| truth, MAE | 0.80 | 1.80 |
| completeness, MAE | 0.87 | 1.20 |
| yes/no accuracy | 88% (44 of 50) | 68% |

- The scorer beats the baseline on new questions. Only 10 answers, so it's a good sign, not proof.
- With my own yes/no labels, completeness MAE is 0.61: Qwen's mistakes add 0.26.
- Qwen avoids extreme truth scores: my 5s became 4, my 1s became 2 or 3.
- Key points must be neither too narrow ("file paths or URLs") nor too vague.
- Missing rule: how to score truth for true but off-topic answers.

## 2026-12-30: practice mode

- practice.py asks a random question, scores the answer and shows the missed points.
- Map.merge: truth 3, fair score 5. Completeness 3.8, fair score 4.4.
- Lambdas: truth 2, fair score about 4. Completeness 4.3 is fair.
- Qwen punished my English ("8 java"), but missed a real mistake about LambdaMetafactory.
- It can't reliably check facts that are not in the reference.