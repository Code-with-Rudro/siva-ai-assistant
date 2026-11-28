
"""
Tools: Enables agents to execute specific actions
in external systems.

Using local Ollama with Qwen 2.5 7B.
"""

import json
import requests
from openai import OpenAI


client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "qwen2.5:7b"


def get_weather(latitude, longitude):
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,wind_speed_10m"
        },
        timeout=15
    )

    response.raise_for_status()
    data = response.json()

    return data["current"]


def call_function(name, args):
    if name == "get_weather":
        return get_weather(**args)

    raise ValueError(f"Unknown function: {name}")


def intelligence_with_tools(prompt: str) -> str:

    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": (
                    "Get current temperature and wind speed "
                    "for provided coordinates."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "latitude": {"type": "number"},
                        "longitude": {"type": "number"}
                    },
                    "required": ["latitude", "longitude"]
                }
            }
        }
    ]

    input_messages = [
        {"role": "user", "content": prompt}
    ]

    # Step 1: Send prompt and available tools to the model
    response = client.chat.completions.create(
        model=MODEL,
        messages=input_messages,
        tools=tools,
        tool_choice="auto"
    )

    assistant_message = response.choices[0].message

    # Step 2: Handle function calls
    if assistant_message.tool_calls:

        input_messages.append(assistant_message)

        for tool_call in assistant_message.tool_calls:

            # Step 3: Execute the requested function
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)

            print(f"\nTool selected: {name}")
            print(f"Tool arguments: {args}")

            result = call_function(name, args)

            print(f"Tool result: {result}")

            # Step 4: Send tool result back to the model
            input_messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        # Step 5: Generate final response
        final_response = client.chat.completions.create(
            model=MODEL,
            messages=input_messages
        )

        return final_response.choices[0].message.content or ""

    return assistant_message.content or ""


if __name__ == "__main__":

    result = intelligence_with_tools(
        prompt="What's the weather like in Paris today?"
    )

    print("\nTool Calling Output:")
    print(result)
