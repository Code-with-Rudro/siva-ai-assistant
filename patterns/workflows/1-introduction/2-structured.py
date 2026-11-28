
import json

from openai import OpenAI
from pydantic import BaseModel


# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)


# Step 1: Define the response format

class CalendarEvent(BaseModel):
    name: str
    date: str
    participants: list[str]


# Step 2: Call the model

completion = client.chat.completions.create(
    model="qwen2.5:7b",
    messages=[
        {
            "role": "system",
            "content": (
                "Extract the event information. "
                "Return only valid JSON with these fields: "
                "name, date, participants."
            )
        },
        {
            "role": "user",
            "content": (
                "Alice and Bob are going to a science fair on Friday."
            ),
        },
    ],
    response_format={"type": "json_object"},
)


# Step 3: Parse and validate the response

response = completion.choices[0].message.content

event = CalendarEvent.model_validate_json(response)


# Step 4: Display structured output

print("\nStructured Event Output:\n")

print(event.model_dump_json(indent=2))

print("\nIndividual Fields:")
print("Event Name:", event.name)
print("Date:", event.date)
print("Participants:", event.participants)
