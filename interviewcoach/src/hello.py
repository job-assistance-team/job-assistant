import ollama

question = "What is dynamic dispatching in java?"

stream = ollama.chat(
    model="qwen3:4b-instruct",
    messages=[{"role": "user", "content": question}],
    stream=True
)

for chunk in stream:
    print(chunk.message.content, end="", flush=True)
