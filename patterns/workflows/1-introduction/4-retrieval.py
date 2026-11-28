
import json
from pathlib import Path

from openai import OpenAI
from pydantic import BaseModel, Field


# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# Locate knowledge base
KB_PATH = Path(__file__).parent / "kb.json"


# --------------------------------------------------------------
# Define knowledge base retrieval tool
# --------------------------------------------------------------

def search_kb(question: str):
    """
    Load the knowledge base from kb.json.
    This is a mock retrieval function.
    """

    with open(KB_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------------------
# Step 1: Define tool schema
# --------------------------------------------------------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_kb",
            "description": (
                "Retrieve information from the e-commerce "
                "knowledge base to answer store-related questions."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"}
                },
                "required": ["question"],
                "additionalProperties": False
            }
        }
    }
]


system_prompt = (
    "You are a helpful assistant that answers questions "
    "about our e-commerce store using the knowledge base. "
    "Use search_kb for store-related questions. "
    "Do not invent information."
)


messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "What is the return policy?"}
]


# --------------------------------------------------------------
# Step 2: Ask model to select tool
# --------------------------------------------------------------

completion = client.chat.completions.create(
    model="qwen2.5:7b",
    messages=messages,
    tools=tools,
    tool_choice="auto"
)


# --------------------------------------------------------------
# Step 3: Execute requested tool
# --------------------------------------------------------------

assistant_message = completion.choices[0].message

if assistant_message.tool_calls:

    messages.append(
        assistant_message.model_dump(exclude_none=True)
    )

    for tool_call in assistant_message.tool_calls:

        name = tool_call.function.name
        args = json.loads(tool_call.function.arguments)

        print("\nCalling tool:", name)

        if name == "search_kb":
            result = search_kb(**args)
        else:
            raise ValueError(f"Unknown tool: {name}")

        print("Knowledge base loaded successfully.")

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result)
        })

else:
    raise RuntimeError(
        "The model did not request the knowledge-base tool."
    )


# --------------------------------------------------------------
# Step 4: Define structured response
# --------------------------------------------------------------

class KBResponse(BaseModel):
    answer: str = Field(
        description="The answer to the user's question."
    )

    source: int = Field(
        description="The record ID of the answer."
    )


# --------------------------------------------------------------
# Step 5: Generate final answer
# --------------------------------------------------------------

completion_2 = client.chat.completions.create(
    model="qwen2.5:7b",
    messages=messages + [
        {
            "role": "system",
            "content": (
                "Answer using only the supplied knowledge base. "
                "Return valid JSON with answer and source. "
                "Use the actual record ID as source."
            )
        }
    ],
    response_format={"type": "json_object"}
)


final_response = KBResponse.model_validate_json(
    completion_2.choices[0].message.content
)


print("\n========== KNOWLEDGE BASE RESPONSE ==========")

print(final_response.model_dump_json(indent=2))

print("\nAnswer:", final_response.answer)
print("Source ID:", final_response.source)


# --------------------------------------------------------------
# Step 6: Test unrelated question
# --------------------------------------------------------------

print("\n========== UNRELATED QUESTION TEST ==========")

unrelated_question = "What is the weather in Tokyo?"

print("Question:", unrelated_question)
print("This question is outside the e-commerce knowledge base.")
