
from openai import OpenAI

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

completion = client.chat.completions.create(
    model="qwen2.5:7b",
    messages=[
        {
            "role": "system",
            "content": "You're a helpful assistant."
        },
        {
            "role": "user",
            "content": "Write a limerick about the Python programming language."
        },
    ],
)

response = completion.choices[0].message.content

print("\nAI Response:\n")
print(response)

