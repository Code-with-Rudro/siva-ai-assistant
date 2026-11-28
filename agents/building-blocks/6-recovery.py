
"""
Recovery: Manages failures and exceptions gracefully
in agent workflows.

Demonstrates structured extraction and fallback handling.
Using local Ollama with Qwen 2.5 7B.
"""

import json
from typing import Optional

from openai import OpenAI
from pydantic import BaseModel, ValidationError


client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "qwen2.5:7b"


class UserInfo(BaseModel):
    name: str
    email: str
    age: Optional[int] = None


def resilient_intelligence(prompt: str) -> str:

    # Step 1: Extract user information
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract user information from the text. "
                    "Return JSON with name, email, and age. "
                    "If age is not provided, return null."
                )
            },
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The model returned an empty response.")

    # Step 2: Validate extracted information
    try:
        user_data = UserInfo.model_validate(json.loads(content))

    except (json.JSONDecodeError, ValidationError) as error:
        raise ValueError(
            f"Invalid user information: {error}"
        ) from error

    # Step 3: Try to access the age
    try:
        age = user_data.age

        if age is None:
            raise ValueError("Age is not available.")

        return f"User is {age} years old"

    # Step 4: Fallback when age is unavailable
    except (TypeError, ValueError):
        print("Age not available, using fallback information...")

        return (
            f"User {user_data.name} "
            f"has email {user_data.email}"
        )


if __name__ == "__main__":

    result = resilient_intelligence(
        "My name is John Smith and my email is john@example.com"
    )

    print("\nRecovery Output:")
    print(result)
