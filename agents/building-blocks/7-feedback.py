
"""
Feedback: Provides strategic points where human
judgment is required.

Implements human approval workflows.

Using local Ollama with Qwen 2.5 7B.
"""

from openai import OpenAI


client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "qwen2.5:7b"


def get_human_approval(content: str) -> bool:
    print(f"Generated content:\n{content}\n")

    response = input("Approve this? (y/n): ")

    return response.strip().lower().startswith("y")


def intelligence_with_human_feedback(prompt: str) -> None:

    # Step 1: Generate AI content
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    draft_response = response.choices[0].message.content or ""

    # Step 2: Ask for human approval
    if get_human_approval(draft_response):
        print("Final answer approved")
    else:
        print("Answer not approved")


if __name__ == "__main__":
    intelligence_with_human_feedback(
        "Write a short poem about technology"
    )
