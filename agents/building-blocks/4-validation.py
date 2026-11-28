
"""
Validation: Ensures LLM outputs match predefined data schemas.

Uses Pydantic for structured data validation
and local Ollama with Qwen 2.5 7B.
"""

import json
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError


client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "qwen2.5:7b"


class TaskResult(BaseModel):
    """Expected structure of the extracted task."""

    task: str
    completed: bool
    priority: int = Field(ge=1, le=5)


def structured_intelligence(prompt: str) -> TaskResult:

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract task information from the user input. "
                    "Return only valid JSON with these fields: "
                    "task (string), completed (boolean), "
                    "priority (integer from 1 to 5). "
                    "Use priority 5 for high priority and 1 for low priority. "
                    "If the task is not explicitly completed, "
                    "set completed to false."
                )
            },
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The model returned an empty response.")

    try:
        data = json.loads(content)
        return TaskResult.model_validate(data)

    except (json.JSONDecodeError, ValidationError) as error:
        raise ValueError(
            f"LLM output failed validation: {error}"
        ) from error


if __name__ == "__main__":

    result = structured_intelligence(
        "I need to complete the project presentation by Friday, "
        "it's high priority"
    )

    print("Structured Output:")
    print(result.model_dump_json(indent=2))

    print(f"Extracted task: {result.task}")
