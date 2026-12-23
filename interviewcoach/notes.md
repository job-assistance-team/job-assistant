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