
"""
Memory: Stores and retrieves relevant information across interactions.

Demonstrates short-term conversational memory
using conversation history.

Using local Ollama with Qwen 2.5 7B.
"""

from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "qwen2.5:7b"


def ask_joke_without_memory():
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": "Tell me a joke about programming"}
        ]
    )
    return response.choices[0].message.content or ""


def ask_followup_without_memory():
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": "What was my previous question?"}
        ]
    )
    return response.choices[0].message.content or ""


def ask_followup_with_memory(joke_response: str):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": "Tell me a joke about programming"},
            {"role": "assistant", "content": joke_response},
            {"role": "user", "content": "What was my previous question?"}
        ]
    )
    return response.choices[0].message.content or ""


if __name__ == "__main__":

    print("1. JOKE WITHOUT MEMORY:")
    joke_response = ask_joke_without_memory()
    print(joke_response, "\n")

    print("2. FOLLOW-UP WITHOUT MEMORY:")
    confused_response = ask_followup_without_memory()
    print(confused_response, "\n")

    print("3. FOLLOW-UP WITH MEMORY:")
    memory_response = ask_followup_with_memory(joke_response)
    print(memory_response)
