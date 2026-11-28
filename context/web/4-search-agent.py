
from tools import SearchAgent


# --------------------------------------------------------------
# Initialize Search Agent
# --------------------------------------------------------------

agent = SearchAgent(
    model="qwen2.5:7b",
    verbose=True
)


# --------------------------------------------------------------
# Example Queries
# --------------------------------------------------------------

examples = [
    {
        "name": "1. No tool call (direct response)",
        "query": "What can you do?"
    },
    {
        "name": "2. Handbook search only",
        "query": (
            "What are the requirements for registering an AI "
            "system in the Algorithm Register?"
        )
    },
    {
        "name": "3. Get specific web page",
        "query": (
            "Fetch and summarize this webpage: "
            "https://www.python.org/about/"
        )
    },
    {
        "name": "4. Web search only",
        "query": (
            "Use web search to find current policies about AI "
            "implementation in Dutch government services."
        )
    },
    {
        "name": "5. Multiple tool calls",
        "query": (
            "First, search the handbook for IAMA requirements. "
            "Then search official government websites for "
            "additional information about IAMA."
        )
    }
]


# --------------------------------------------------------------
# Run Examples
# --------------------------------------------------------------

if __name__ == "__main__":

    for example in examples:

        print("\n" + "=" * 70)
        print(example["name"])
        print(f"Query: {example['query']}")
        print("=" * 70)

        result = agent.ask(example["query"])

        print(f"\nAnswer: {result.answer}\n")

        if result.citations:

            print("Citations:")

            for citation in result.citations:

                source = (
                    citation.url
                    or (
                        f"Section {citation.section}"
                        if citation.section else "Source unavailable"
                    )
                )

                print(f"Source: {source}")
                print(f"Text: {citation.text[:150]}...\n")

        else:
            print("No citations available.")
