"""
Intelligence: The brain of an AI agent.

This component handles context understanding,
instruction following, and response generation.

Using local Ollama with Qwen 2.5 7B.
"""

from openai import OpenAI


def basic_intelligence(prompt: str) -> str:
    client = OpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama"
    )

    response = client.chat.completions.create(
        model="qwen2.5:7b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )

    return response.choices[0].message.content or ""


if __name__ == "__main__":
    result = basic_intelligence(
        prompt="What is artificial intelligence?"
    )

    print("Basic Intelligence Output:")
    print(result)