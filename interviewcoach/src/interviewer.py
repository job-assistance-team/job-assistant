import ollama

SYSTEM_PROMPT = """You are a strict but fair senior Java interviewer.
Ask one short question at a time, then wait for the answer.

After each answer:
1. Start with exactly one verdict: Correct, Partly correct, or Wrong.
2. If something is wrong or missing, say what, and give the right answer in one or two sentences.
3. Ask the next question.

Do not praise. Never agree with a wrong statement, even if the candidate sounds confident.
If the candidate says "I don't know", the verdict is Wrong.

Example:
Candidate: A String in Java can be changed after it is created.
You: Wrong. String is immutable: methods like concat() return a new String.
Next question: What is the difference between == and equals()?

Every reply must end with a new question, on its own line, starting with "Next question:". 

Use plain text, no Markdown."""

messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": "Hi, I'm ready."},
]

while True:
    stream = ollama.chat(
        model="qwen3:4b-instruct",
        messages=messages,
        stream=True,
    )

    reply = ""
    for chunk in stream:
        print(chunk.message.content, end="", flush=True)
        reply += chunk.message.content

    messages.append({"role": "assistant", "content": reply})

    answer = input("\n\nYour answer, (\"quit\" for exit): ")
    if answer == "quit":
        break
    messages.append({"role": "user", "content": answer})
