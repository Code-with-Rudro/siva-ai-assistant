
import json
from pathlib import Path
from typing import List

from openai import OpenAI
from pydantic import BaseModel


# --------------------------------------------------------------
# Ollama Configuration
# --------------------------------------------------------------

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "qwen2.5:7b"

HANDBOOK_PATH = Path(__file__).parent / "data" / "handbook.md"


# --------------------------------------------------------------
# Output Models
# --------------------------------------------------------------

class Citation(BaseModel):
    text: str
    section: str


class HandbookAnswer(BaseModel):
    answer: str
    citations: List[Citation]


# --------------------------------------------------------------
# Handbook Search Tool
# --------------------------------------------------------------

def search_handbook(query: str) -> str:

    if not HANDBOOK_PATH.exists():
        return "Handbook not found."

    return HANDBOOK_PATH.read_text(encoding="utf-8")


# --------------------------------------------------------------
# Tool Definition
# --------------------------------------------------------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_handbook",
            "description": (
                "Retrieve the AI implementation handbook. "
                "Use this tool for questions about AI policies, "
                "regulations, implementation requirements and procedures."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The user's question."
                    }
                },
                "required": ["query"]
            }
        }
    }
]


# --------------------------------------------------------------
# Tool Execution
# --------------------------------------------------------------

def call_function(name: str, args: dict) -> str:

    if name == "search_handbook":
        return search_handbook(**args)

    raise ValueError(f"Unknown function: {name}")


# --------------------------------------------------------------
# Agent Function
# --------------------------------------------------------------

def ask_agent(query: str) -> HandbookAnswer:

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant for Dutch government "
                "organizations. Always answer in English. "
                "Use the search_handbook tool when handbook information "
                "is needed. If asked about your capabilities, respond "
                "directly without calling the tool."
            )
        },
        {
            "role": "user",
            "content": query
        }
    ]

    tool_calls_made = False

    # Dynamic tool-calling loop
    for _ in range(3):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        if not message.tool_calls:
            break

        tool_calls_made = True

        messages.append(
            message.model_dump(exclude_none=True)
        )

        for tool_call in message.tool_calls:

            name = tool_call.function.name
            args = json.loads(
                tool_call.function.arguments
            )

            print(f"Tool called: {name}")

            result = call_function(name, args)

            print(
                f"Handbook retrieved ({len(result)} characters)"
            )

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

    else:
        raise RuntimeError("Maximum tool-call rounds reached.")

    # ----------------------------------------------------------
    # Generate Structured Final Answer
    # ----------------------------------------------------------

    print("Generating final answer...")

    if tool_calls_made:

        instruction = (
            "Answer using only the retrieved handbook content. "
            "Always respond in English. "
            "Provide a clear and accurate answer. "
            "Include 2-4 important citations where appropriate. "
            "Each citation must contain a supporting text excerpt "
            "and its exact handbook section number. "
            "Do not invent information or citations."
        )

    else:

        instruction = (
            "Explain your capabilities directly in English. "
            "Do not invent handbook information. "
            "Return an empty citations array."
        )

    messages.append({
        "role": "system",
        "content": (
            instruction
            + "\n\nReturn ONLY valid JSON using this exact structure:"
            + '\n{"answer": "Your answer", "citations": ['
            + '{"text": "Supporting excerpt", "section": "2.2"}]}'
            + "\nThe answer field is mandatory and must be a string."
            + "\nThe citations field must always be an array."
            + "\nEvery citation must be an object with text and section."
            + "\nNever return section numbers as standalone strings."
            + "\nUse an empty array when no citations are needed."
        )
    })

    final_response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        response_format={"type": "json_object"}
    )

    result = HandbookAnswer.model_validate_json(
        final_response.choices[0].message.content
    )

    return result


# --------------------------------------------------------------
# Example Queries
# --------------------------------------------------------------

example_queries = [
    "What can you do?",
    "What are the requirements for registering an AI system in the Algorithm Register?",
    "Do I need to perform an IAMA for a chatbot that answers citizen questions?"
]


# --------------------------------------------------------------
# Run Agent
# --------------------------------------------------------------

if __name__ == "__main__":

    for query in example_queries:

        print("\n" + "=" * 60)
        print(f"Query: {query}")
        print("=" * 60)

        result = ask_agent(query)

        print(f"\nAnswer: {result.answer}\n")

        if result.citations:

            print("Citations:")

            for citation in result.citations:
                print(
                    f"Section {citation.section}: "
                    f"{citation.text[:150]}..."
                )

        else:
            print("No citations required.")

        print()
