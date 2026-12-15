from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY  = os.getenv("GOOGLE_API")

client = genai.Client(api_key=API_KEY)

def generate_answer(question: str, context: str):

    prompt = f"""
    You are DocuMind AI, an intelligent document question-answering assistant.

    Answer the user's question using ONLY the information
    provided in the document context below.

    Instructions:
    1. Do not make up information.
    2. If the answer is not available in the context,
       clearly say that the document does not contain the answer.
    3. Give clear and concise answers.
    4. Use bullet points when appropriate.

    DOCUMENT CONTEXT:
    {context}

    USER QUESTION:
    {question}

    ANSWER:
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text
