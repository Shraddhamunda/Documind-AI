import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY=os.getenv("GOOGLE_API")

required_settings = {
    "API_KEY":API_KEY
}

missing = [key for key,value in required_settings.items() if not value]

if missing:
    raise RuntimeError(
        f"Missing GOOGLE environment variable: {missing}"
    )

client = genai.Client(api_key=API_KEY)



def generate_document_embeddings(chunks: list[dict]):
    """Generate embeddings for all document chunks."""

    texts = [chunk["content"] for chunk in chunks]

    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
        config={
            "output_dimensionality": 768
        }
    )

    return [
        embedding.values
        for embedding in result.embeddings
    ]



def generate_question_embedding(question: str):
    """Generate an embedding for a single user question."""

    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=question,
        config={
            "output_dimensionality": 768
        }
    )

    embedding = result.embeddings[0].values

    return embedding
