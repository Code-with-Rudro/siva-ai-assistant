
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Ollama-compatible API configuration
client = AsyncOpenAI(
    base_url=os.getenv("OLLAMA_BASE_URL"),
    api_key=os.getenv("OLLAMA_API_KEY")
)

MODEL = os.getenv("LLM_MODEL")


async def generate_response(prompt: str) -> str:
    """Generate an AI response using the local Ollama model."""

    response = await client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful AI assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7
    )

    return response.choices[0].message.content


async def main():
    answer = await generate_response(
        "Explain what Model Context Protocol (MCP) is in simple words."
    )

    print("\nAI Assistant Response:")
    print(answer)

    await client.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
