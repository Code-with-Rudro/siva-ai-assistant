
import asyncio
import uuid

from document_rag import (
    initialize_document_collection,
    store_document,
    search_document
)


async def main():

    chat_id = "test_chat_001"
    document_id = str(uuid.uuid4())

    filename = "sample.pdf"

    pages = [
        {
            "page": 1,
            "text": """
            Smart Wildlife Monitoring System uses IoT sensors
            and Machine Learning to detect wild animals.

            Cameras capture animal images and the machine
            learning model identifies animal species.

            The system sends alerts to farmers and forest officials
            to prevent human-animal conflicts.
            """
        }
    ]

    # Initialize collection
    initialize_document_collection()

    # Store document
    print("\nStoring document...")

    result = await store_document(
        chat_id=chat_id,
        document_id=document_id,
        filename=filename,
        pages=pages
    )

    print("Storage result:", result)

    # Search document
    print("\nSearching document...")

    results = await search_document(
        query="How does the system identify wild animals?",
        chat_id=chat_id
    )

    for item in results:
        print("\nFilename:", item["filename"])
        print("Page:", item["page"])
        print("Content:", item["text"])
        print("Score:", item["score"])

    # Test chat isolation
    print("\nTesting chat isolation...")

    isolated_results = await search_document(
        query="How does the system identify wild animals?",
        chat_id="different_chat_002"
    )

    print("Results from another chat:", isolated_results)

    assert results, "Document retrieval failed!"
    assert not isolated_results, "Chat isolation failed!"

    print("\nDOCUMENT RAG TEST PASSED!")


if __name__ == "__main__":
    asyncio.run(main())
