import sys
import os
import uuid

import httpx
from dotenv import load_dotenv
from qdrant_client import QdrantClient, models

load_dotenv()

# Configuration
QDRANT_URL = os.getenv("QDRANT_URL")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION")
OLLAMA_URL = "http://localhost:11434"
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")

# Qdrant connection
qdrant = QdrantClient(url=QDRANT_URL)


async def generate_embedding(text: str) -> list[float]:
    """Generate a vector embedding using Ollama."""

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{OLLAMA_URL}/api/embed",
            json={
                "model": EMBEDDING_MODEL,
                "input": text
            }
        )

        response.raise_for_status()

        return response.json()["embeddings"][0]


def initialize_memory():
    """Create the Qdrant collection if it does not exist."""

    if not qdrant.collection_exists(COLLECTION_NAME):

        qdrant.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=768,
                distance=models.Distance.COSINE
            )
        )

        print("Qdrant memory collection created!", file=sys.stderr)

    else:
        print("Qdrant memory collection already exists!", file=sys.stderr)


async def save_memory(text: str):
    """Save information in persistent vector memory."""

    vector = await generate_embedding(text)

    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            models.PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "text": text
                }
            )
        ]
    )

    return "Memory saved successfully!"


async def search_memory(query: str, limit: int = 3):
    """Retrieve relevant information from memory."""

    vector = await generate_embedding(query)

    results = qdrant.query_points(
        collection_name=COLLECTION_NAME,
        query=vector,
        limit=limit,
        with_payload=True
    )

    return [
        point.payload["text"]
        for point in results.points
        if point.payload and "text" in point.payload
    ]



async def main():
    initialize_memory()

    # Save a memory
    text = "My name is Rudro and my preferred programming language is Python."

    result = await save_memory(text)
    print("\nSave result:", result)

    # Retrieve a memory
    memories = await search_memory(
        "Which programming language do I prefer?"
    )

    print("\nRetrieved memories:")

    for memory in memories:
        print("-", memory)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
