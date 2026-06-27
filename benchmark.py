import ollama
import time

start = time.perf_counter()

stream = ollama.chat(
    model="qwen2.5:3b",
    messages=[
        {
            "role": "user",
            "content": "Say hello."
        }
    ],
    stream=True,
)

first = True

for chunk in stream:
    if first:
        ttft = time.perf_counter() - start
        print("TTFT:", ttft)
        first = False