
import json
from openai import OpenAI
from tools import add

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

model = "qwen2.5:7b"

# Define tools for the model
tools = [
    {
        "type": "function",
        "function": {
            "name": "add",
            "description": "Add two numbers together",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "integer",
                        "description": "First number"
                    },
                    "b": {
                        "type": "integer",
                        "description": "Second number"
                    }
                },
                "required": ["a", "b"]
            }
        }
    }
]

# User query
query = "Calculate 25 + 17"

print(f"User Query: {query}")

# Send request to Qwen
response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "user", "content": query}
    ],
    tools=tools,
    tool_choice="auto"
)

assistant_message = response.choices[0].message

# Handle tool calls
if assistant_message.tool_calls:

    messages = [
        {"role": "user", "content": query},
        assistant_message.model_dump(exclude_none=True)
    ]

    for tool_call in assistant_message.tool_calls:

        tool_name = tool_call.function.name
        tool_args = json.loads(tool_call.function.arguments)

        print(f"\nCalling Python function: {tool_name}")
        print(f"Arguments: {tool_args}")

        if tool_name == "add":
            result = add(**tool_args)
        else:
            raise ValueError(f"Unknown tool: {tool_name}")

        print(f"Function Result: {result}")

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(result)
        })

    # Get final AI response
    final_response = client.chat.completions.create(
        model=model,
        messages=messages,
        tool_choice="none"
    )

    print("\nAI Final Response:")
    print(final_response.choices[0].message.content)

else:
    print("\nAI Response:")
    print(assistant_message.content)

client.close()
