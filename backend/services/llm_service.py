from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY  = os.getenv("GOOGLE_API")

client = genai.Client(api_key=API_KEY)


def generate_answer(question: str, sources: list[dict]):

    context_parts = []

    for index, source in enumerate(sources, start=1):
        context_parts.append(
            f"""
            [Source {index}]
            Page: {source['page_number']}
            Content: {source['content']}
            """
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
    You are DocuMind AI, a document question-answering assistant.

    Answer the user's question using ONLY the provided sources.

    Instructions:
    1. Do not invent information.
    2. Cite claims using [Source 1], [Source 2], etc.
    3. Use citations next to the claims they support.
    4. If the sources do not contain the answer,
       clearly say that the information was not found.
    5. Give clear and concise answers.

    DOCUMENT SOURCES:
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

