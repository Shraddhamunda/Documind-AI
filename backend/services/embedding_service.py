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

def generate_embedding(text:str):
    result = client.models.embed_content(
        model = "gemini-embedding-001",
        contents=text
    )

    return result.embeddings[0].values

if __name__ == "__main__":
    embedding = generate_embedding("what is the meaning of life?")
    print("Embedding dimensions:", len(embedding))
    print("First five values:", embedding[:5])
