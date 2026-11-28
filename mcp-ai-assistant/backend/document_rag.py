
import os
import uuid

from dotenv import load_dotenv
from qdrant_client import QdrantClient, models

from memory import generate_embedding

load_dotenv()

# ==========================================
# CONFIGURATION
# ==========================================

QDRANT_URL = os.getenv("QDRANT_URL")

DOCUMENT_COLLECTION = "siva_document_chunks"

VECTOR_SIZE = 768

qdrant = QdrantClient(url=QDRANT_URL)


# ==========================================
# INITIALIZE DOCUMENT COLLECTION
# ==========================================

def initialize_document_collection():
    """Create a separate collection for uploaded documents."""

    if not qdrant.collection_exists(DOCUMENT_COLLECTION):

        qdrant.create_collection(
            collection_name=DOCUMENT_COLLECTION,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )

        print("Document RAG collection created!")

    else:
        print("Document RAG collection already exists!")


# ==========================================
# TEXT CHUNKING
# ==========================================

def split_into_chunks(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 150
) -> list[str]:
    """Split document text into overlapping chunks."""

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk size or overlap.")

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):

        end = min(start + chunk_size, len(words))

        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        if end == len(words):
            break

        start = end - overlap

    return chunks


# ==========================================
# STORE DOCUMENT CHUNKS
# ==========================================

async def store_document(
    chat_id: str,
    document_id: str,
    filename: str,
    pages: list[dict]
) -> dict:
    """Generate embeddings and store document chunks."""

    if not chat_id or not document_id or not filename:
        raise ValueError("Chat ID, document ID and filename are required.")

    if not pages:
        raise ValueError("No document content to store.")

    points = []
    chunk_count = 0

    for page_data in pages:

        page_number = page_data["page"]
        page_text = page_data["text"]

        chunks = split_into_chunks(page_text)

        for chunk_index, chunk in enumerate(chunks):

            vector = await generate_embedding(chunk)

            points.append(
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vector,
                    payload={
                        "chat_id": chat_id,
                        "document_id": document_id,
                        "filename": filename,
                        "page": page_number,
                        "chunk_index": chunk_index,
                        "text": chunk
                    }
                )
            )

            chunk_count += 1

    if not points:
        raise ValueError("No readable text chunks found.")

    qdrant.upload_points(
        collection_name=DOCUMENT_COLLECTION,
        points=points,
        batch_size=32,
        wait=True
    )

    return {
        "document_id": document_id,
        "filename": filename,
        "chunks_stored": chunk_count,
        "status": "success"
    }


# ==========================================
# SEARCH DOCUMENT CONTENT
# ==========================================

async def search_document(
    query: str,
    chat_id: str,
    limit: int = 5,
    document_id: str | None = None
) -> list[dict]:
    """Retrieve relevant chunks from the active chat only."""

    if not query.strip() or not chat_id:
        return []

    query_vector = await generate_embedding(query)

    conditions = [
        models.FieldCondition(
            key="chat_id",
            match=models.MatchValue(value=chat_id)
        )
    ]

    if document_id:
        conditions.append(
            models.FieldCondition(
                key="document_id",
                match=models.MatchValue(value=document_id)
            )
        )

    results = qdrant.query_points(
        collection_name=DOCUMENT_COLLECTION,
        query=query_vector,
        query_filter=models.Filter(
            must=conditions
        ),
        limit=limit,
        with_payload=True
    )

    retrieved = []

    for point in results.points:

        payload = point.payload or {}

        retrieved.append({
            "filename": payload.get("filename"),
            "document_id": payload.get("document_id"),
            "page": payload.get("page"),
            "text": payload.get("text"),
            "score": point.score
        })

    return retrieved


# ==========================================
# DELETE DOCUMENT
# ==========================================

def delete_document(
    chat_id: str,
    document_id: str
) -> None:
    """Delete one document belonging to a specific chat."""

    qdrant.delete(
        collection_name=DOCUMENT_COLLECTION,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="chat_id",
                        match=models.MatchValue(value=chat_id)
                    ),
                    models.FieldCondition(
                        key="document_id",
                        match=models.MatchValue(value=document_id)
                    )
                ]
            )
        ),
        wait=True
    )

    print(f"Deleted document: {document_id}")
