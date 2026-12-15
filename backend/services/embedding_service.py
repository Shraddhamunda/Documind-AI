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

def generate_embeddings(chunks: list[str]):
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=chunks,
        config={
            "output_dimensionality": 3072
        }
    )

    embeddings = [
        embedding.values
        for embedding in result.embeddings
    ]

    return embeddings
