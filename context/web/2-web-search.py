
from typing import List

from ddgs import DDGS
from openai import OpenAI
from pydantic import BaseModel

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "qwen2.5:7b"


# Define output models
class Citation(BaseModel):
    text: str
    url: str


class SearchResult(BaseModel):
    answer: str
    citations: List[Citation]


# Configure domain restrictions
domains = [
    "rijksoverheid.nl",
    "tweedekamer.nl",
    "cbs.nl",
]

query = (
    "What are the current policies and regulations regarding AI "
    "implementation in Dutch government services, and what are "
    "the key requirements for public sector AI adoption?"
)


# Perform web search
print("Searching official Dutch government websites...")

search_results = []

with DDGS() as ddgs:
    for domain in domains:
        results = ddgs.text(
            f"site:{domain} {query}",
            max_results=3
        )

        for item in results:
            search_results.append({
                "title": item.get("title", ""),
                "url": item.get("href", ""),
                "snippet": item.get("body", "")
            })


if not search_results:
    raise RuntimeError(
        "No search results found. Please try again."
    )

print(f"Found {len(search_results)} search results.")


# Prepare search context
search_context = "\n\n".join(
    [
        f"Title: {item['title']}\n"
        f"URL: {item['url']}\n"
        f"Content: {item['snippet']}"
        for item in search_results
    ]
)


# Generate structured answer using Qwen
print("\nGenerating answer using Qwen...")

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {
            "role": "system",
            "content": (
                "You are a policy research assistant. "
                "Answer in English using only the supplied search results. "
                "Return valid JSON with exactly two fields: "
                "'answer' (string) and 'citations' (array). "
                "Each citation must contain 'text' and 'url'. "
                "Use only URLs supplied in the search results. "
                "Do not invent facts or citations."
            )
        },
        {
            "role": "user",
            "content": (
                f"Question: {query}\n\n"
                f"Search results:\n{search_context}"
            )
        }
    ],
    response_format={"type": "json_object"}
)


# Validate response
result = SearchResult.model_validate_json(
    response.choices[0].message.content
)


# Display results
print("\n========== STRUCTURED SEARCH RESULT ==========")
print(result.model_dump_json(indent=2))

print("\n========== ANSWER ==========")
print(result.answer)

print("\n========== CITATIONS ==========")

for citation in result.citations:
    print(f"\nSource: {citation.text}")
    print(f"URL: {citation.url}")
