import ollama

SYSTEM_PROMPT = """You are a Java interviewer.
    Ask one short question at a time, then wait for the answer.
    After each answer, give short feedback and ask the next question.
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
