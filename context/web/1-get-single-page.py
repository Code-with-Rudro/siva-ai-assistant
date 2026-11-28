
from docling.document_converter import DocumentConverter
from openai import OpenAI
from pydantic import BaseModel, HttpUrl

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

converter = DocumentConverter()

MODEL = "qwen2.5:7b"


# Define output model
class Source(BaseModel):
    url: HttpUrl


class Summary(BaseModel):
    summary: str


# Extract content from webpage
test_url = "https://www.python.org/about/"

source = Source(url=test_url)

print("Extracting webpage content...")

page_content = converter.convert(str(source.url))
markdown_content = page_content.document.export_to_markdown()

print("\nWebpage content extracted successfully!")
print("\nGenerating summary using Qwen...")


# Generate structured summary
response = client.chat.completions.create(
    model=MODEL,

messages=[
    {
        "role": "system",
        "content": (
            "You are a webpage summarization assistant. "
            "Return ONLY valid JSON with exactly one field named "
            "'summary'. The value must be a short string."
        )
    },
    {
        "role": "user",
        "content": (
            "Summarize this webpage in 3-5 sentences. "
            "Follow the required JSON format:\n\n"
            + markdown_content
        )
    }
],

    response_format={"type": "json_object"}
)

result = Summary.model_validate_json(
    response.choices[0].message.content
)

print("\n========== SUMMARY ==========")
print(result.summary)
