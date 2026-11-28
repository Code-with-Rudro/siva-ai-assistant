
from mem0 import Memory

# --------------------------------------------------------------
# Local Mem0 configuration: Ollama + Qdrant
# --------------------------------------------------------------

config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "collection_name": "mem0_ollama_local",
            "embedding_model_dims": 768,
            "host": "localhost",
            "port": 6333,
        },
    },
    "llm": {
        "provider": "ollama",
        "config": {
            "model": "llama3.2:3b",
            "ollama_base_url": "http://localhost:11434",
            "temperature": 0.1,
            "max_tokens": 2000,
        },
    },
    "embedder": {
        "provider": "ollama",
        "config": {
            "model": "nomic-embed-text",
            "ollama_base_url": "http://localhost:11434",
            "embedding_dims": 768,
        },
    },
}

# Initialize Mem0
print("Initializing local Mem0...")
m = Memory.from_config(config)

print("Mem0 initialized successfully!")

# --------------------------------------------------------------
# Conversation
# --------------------------------------------------------------

messages = [
    {
        "role": "user",
        "content": "I'm planning to watch a movie tonight. Any recommendations?",
    },
    {
        "role": "assistant",
        "content": "How about a thriller movie? They can be quite engaging.",
    },
    {
        "role": "user",
        "content": "I'm not a big fan of thriller movies but I love sci-fi movies.",
    },
    {
        "role": "assistant",
        "content": "I'll suggest sci-fi movies in the future.",
    },
]

# --------------------------------------------------------------
# Store memories
# --------------------------------------------------------------

print("\nStoring memories...")

result = m.add(
    messages,
    user_id="default_user",
    metadata={"category": "movie_recommendations"},
)

print("\nMemory storage result:")
print(result)

# --------------------------------------------------------------
# Retrieve all memories
# --------------------------------------------------------------

print("\nRetrieving all memories...")

all_memories = m.get_all(
    filters={"user_id": "default_user"}
)

print("\nAll memories:")
print(all_memories)

# --------------------------------------------------------------
# Search memories
# --------------------------------------------------------------

print("\nSearching related memories...")

related_memories = m.search(
    query="What do you know about my movie preferences?",
    filters={"user_id": "default_user"},
)

print("\nSearch results:")
print(related_memories)

print("\nLocal Mem0 test completed!")
