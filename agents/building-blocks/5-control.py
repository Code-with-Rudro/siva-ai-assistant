
"""
Control: Provides deterministic decision-making
and process flow control.

Uses LLM intent classification and Python routing.
Local model: Ollama Qwen 2.5 7B.
"""

import json
from typing import Literal

from openai import OpenAI
from pydantic import BaseModel, Field


client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "qwen2.5:7b"


class IntentClassification(BaseModel):
    intent: Literal["question", "request", "complaint"]
    confidence: float = Field(ge=0, le=1)
    reasoning: str


def classify_intent(user_input: str) -> IntentClassification:

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Classify user input into exactly one category: "
                    "question, request, or complaint. "
                    "Provide your reasoning and confidence level. "
                    "Return valid JSON with intent, confidence, and reasoning."
                )
            },
            {"role": "user", "content": user_input}
        ],
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The model returned an empty response.")

    data = json.loads(content)
    return IntentClassification.model_validate(data)


def route_based_on_intent(
    user_input: str
) -> tuple[str, IntentClassification]:

    classification = classify_intent(user_input)
    intent = classification.intent

    # Deterministic Python routing
    if intent == "question":
        result = answer_question(user_input)

    elif intent == "request":
        result = process_request(user_input)

    elif intent == "complaint":
        result = handle_complaint(user_input)

    else:
        result = "I'm not sure how to help with that."

    return result, classification


def answer_question(question: str) -> str:

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": f"Answer this question: {question}"
            }
        ]
    )

    return response.choices[0].message.content or ""


def process_request(request: str) -> str:
    return f"Processing your request: {request}"


def handle_complaint(complaint: str) -> str:
    return (
        f"I understand your concern about: {complaint}. "
        "Let me escalate this."
    )


if __name__ == "__main__":

    test_inputs = [
        "What is machine learning?",
        "Please schedule a meeting for tomorrow",
        "I'm unhappy with the service quality"
    ]

    for user_input in test_inputs:

        print(f"\nInput: {user_input}")

        result, classification = route_based_on_intent(user_input)

        print(
            f"Intent: {classification.intent} "
            f"(confidence: {classification.confidence})"
        )

        print(f"Reasoning: {classification.reasoning}")
        print(f"Response: {result}")
