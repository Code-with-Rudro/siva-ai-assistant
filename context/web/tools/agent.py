
import json
from typing import List

from openai import OpenAI

from .get_web_page import (
    get_web_page,
    get_tool_definition as get_web_page_tool
)
from .models import AgentAnswer
from .search_handbook import (
    search_handbook,
    get_tool_definition as get_handbook_tool
)
from .web_search import (
    web_search,
    get_tool_definition as get_web_search_tool
)



DEFAULT_SYSTEM_PROMPT = """
You are a research assistant for Dutch government organizations.

You have access to three tools:
1. search_handbook: Search the AI implementation handbook.
2. get_web_page: Fetch a specific webpage using its URL.
3. web_search: Search official government websites.

IMPORTANT TOOL-SELECTION RULES:

- If the user asks about IAMA, Algorithm Register, BIO,
  human oversight, AI risk levels, or any topic covered
  by the AI Implementation Handbook, ALWAYS call
  search_handbook before answering.

- If the user asks about current government policies,
  use web_search.

- If the user provides a webpage URL and requests
  information about it, use get_web_page.

- For follow-up questions, use the conversation history
  to understand the context.

- Do not guess handbook information without retrieving it.

Always answer in English.
Provide citations for retrieved information.
Never invent facts or sources.
"""


def convert_tool_definition(tool: dict) -> dict:
    """Convert Responses API tool format to Chat Completions format."""

    if "function" in tool:
        return tool

    return {
        "type": "function",
        "function": {
            "name": tool["name"],
            "description": tool.get("description", ""),
            "parameters": tool["parameters"]
        }
    }


class SearchAgent:
    """Multi-source search agent with conversation history."""

    def __init__(
        self,
        model: str = "qwen2.5:7b",
        system_prompt: str = None,
        verbose: bool = True,
    ):

        self.client = OpenAI(
            base_url="http://localhost:11434/v1",
            api_key="ollama"
        )

        self.model = model
        self.verbose = verbose
        self.conversation_history: List[dict] = []

        self.system_prompt = system_prompt or DEFAULT_SYSTEM_PROMPT

        raw_tools = [
            get_handbook_tool(),
            get_web_page_tool(),
            get_web_search_tool()
        ]

        self.tools = [
            convert_tool_definition(tool)
            for tool in raw_tools
        ]

    # ----------------------------------------------------------
    # Reset conversation history
    # ----------------------------------------------------------

    def reset(self):
        """Clear the agent's conversation history."""
        self.conversation_history.clear()
        self._log("Conversation history cleared.")

    # ----------------------------------------------------------
    # Execute tools
    # ----------------------------------------------------------

    def _call_function(self, name: str, args: dict) -> str:

        if name == "search_handbook":
            return search_handbook(**args)

        if name == "get_web_page":
            return get_web_page(**args)

        if name == "web_search":
            return web_search(**args)

        raise ValueError(f"Unknown function: {name}")

    # ----------------------------------------------------------
    # Logging
    # ----------------------------------------------------------

    def _log(self, message: str):

        if self.verbose:
            print(message)

    # ----------------------------------------------------------
    # Ask Agent
    # ----------------------------------------------------------

    def ask(self, query: str) -> AgentAnswer:

        messages = [
            {
                "role": "system",
                "content": self.system_prompt
            },
            *self.conversation_history,
            {
                "role": "user",
                "content": query
            }
        ]

        tool_calls_made = []

        for _ in range(5):

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )

            message = response.choices[0].message

            if not message.tool_calls:
                break

            messages.append(
                message.model_dump(exclude_none=True)
            )

            for tool_call in message.tool_calls:

                name = tool_call.function.name

                args = json.loads(
                    tool_call.function.arguments
                )

                self._log(f"Tool called: {name}")

                if name == "get_web_page":
                    self._log(f"URL: {args.get('url')}")

                elif name in ("search_handbook", "web_search"):
                    self._log(f"Query: {args.get('query')}")

                try:
                    result = self._call_function(name, args)

                except Exception as error:
                    result = f"Tool execution failed: {error}"

                self._log(
                    f"Retrieved {len(result)} characters"
                )

                tool_calls_made.append(name)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

        else:
            raise RuntimeError(
                "Maximum tool-call rounds reached."
            )

        if tool_calls_made:
            self._log(
                f"Tools used: {', '.join(tool_calls_made)}"
            )
        else:
            self._log(
                "No tool call needed - responding directly"
            )

        messages.append({
            "role": "system",
            "content": (
                "Generate the final answer in English. "
                "Use the retrieved information when tools were called. "
                "Return ONLY valid JSON with exactly two fields: "
                "'answer' (string) and 'citations' (array). "
                "Each citation must be an object containing "
                "'text', 'url', and 'section'. "
                "Use null when a URL or section is unavailable. "
                "Use only sources actually retrieved. "
                "Do not invent citations. "
                "If no citation is needed, return an empty array."
            )
        })

        final_response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            response_format={"type": "json_object"}
        )

        answer = AgentAnswer.model_validate_json(
            final_response.choices[0].message.content
        )

        self.conversation_history.append({
            "role": "user",
            "content": query
        })

        self.conversation_history.append({
            "role": "assistant",
            "content": answer.answer
        })

        return answer
