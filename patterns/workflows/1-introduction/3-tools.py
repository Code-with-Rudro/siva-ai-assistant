
import json
import requests

from openai import OpenAI
from pydantic import BaseModel, Field


# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)


# Define the weather tool
def get_weather(latitude, longitude):
    """Get current weather from Open-Meteo."""

    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,wind_speed_10m"
        },
        timeout=20
    )

    response.raise_for_status()
    return response.json()["current"]


# Define tool schema
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current temperature and wind speed.",
            "parameters": {
                "type": "object",
                "properties": {
                    "latitude": {"type": "number"},
                    "longitude": {"type": "number"}
                },
                "required": ["latitude", "longitude"],
                "additionalProperties": False
            }
        }
    }
]


# Conversation
messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful weather assistant. "
            "For weather questions, use the get_weather tool. "
            "Paris coordinates are latitude 48.8566 "
            "and longitude 2.3522."
        )
    },
    {
        "role": "user",
        "content": "What's the weather like in Paris today?"
    }
]


# Step 1: Ask model to select a tool
completion = client.chat.completions.create(
    model="qwen2.5:7b",
    messages=messages,
    tools=tools,
    tool_choice="auto"
)


# Step 2: Execute requested tool
assistant_message = completion.choices[0].message

if not assistant_message.tool_calls:
    raise RuntimeError("The model did not request a weather tool.")

messages.append(
    assistant_message.model_dump(exclude_none=True)
)

for tool_call in assistant_message.tool_calls:

    name = tool_call.function.name
    args = json.loads(tool_call.function.arguments)

    print(f"\nCalling tool: {name}")
    print("Arguments:", args)

    if name == "get_weather":
        result = get_weather(**args)
    else:
        raise ValueError(f"Unknown tool: {name}")

    print("Weather data:", result)

    messages.append({
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": json.dumps(result)
    })


# Step 3: Define structured response
class WeatherResponse(BaseModel):
    temperature: float = Field(
        description="Current temperature in Celsius."
    )
    response: str = Field(
        description="Natural language weather summary."
    )


# Step 4: Ask model to interpret tool result
completion_2 = client.chat.completions.create(
    model="qwen2.5:7b",
    messages=messages + [
        {
            "role": "system",
            "content": (
                "Use the weather tool result to answer the user. "
                "Return valid JSON with temperature and response."
            )
        }
    ],
    response_format={"type": "json_object"}
)


# Step 5: Validate and display final response
final_response = WeatherResponse.model_validate_json(
    completion_2.choices[0].message.content
)

print("\n========== FINAL WEATHER RESPONSE ==========")
print(final_response.model_dump_json(indent=2))

print("\nTemperature:", final_response.temperature, "°C")
print("Response:", final_response.response)
