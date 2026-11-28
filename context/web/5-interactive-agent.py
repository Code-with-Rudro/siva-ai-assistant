
from tools import SearchAgent


def main():
    """Run interactive terminal agent."""

    # Connect to the local Ollama model
    agent = SearchAgent(
        model="qwen2.5:7b",
        verbose=True
    )

    print("=" * 70)
    print("Interactive Research Assistant")
    print("Powered by Ollama + Qwen 2.5 7B")
    print("=" * 70)

    print("\nAsk questions about the AI handbook or government AI policies.")
    print("Type 'reset' to clear conversation history.")
    print("Type 'quit' or 'exit' to end the conversation.\n")

    while True:
        try:
            query = input("You: ").strip()

            if not query:
                continue

            if query.lower() in ["quit", "exit", "q"]:
                print("\nGoodbye!")
                break

            if query.lower() == "reset":
                agent.reset()
                print("Conversation history cleared.\n")
                continue

            print()

            result = agent.ask(query)

            print(f"\nAssistant: {result.answer}\n")

            if result.citations:
                print("Citations:")

                for citation in result.citations:
                    source = (
                        citation.url
                        or (f"Section {citation.section}" if citation.section else "Source unavailable")
                    )
                    print(f"  {source}: {citation.text[:100]}...")

                print()

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break

        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    main()
