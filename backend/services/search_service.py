from pgvector import Vector
from database import get_db_connection

RELEVANCE_THRESHOLD = 0.50


def search_document_chunks(
    query_embedding: list[float],
    document_id: str = None,
    match_count: int = 5
):
    if len(query_embedding) != 768:
        raise ValueError("Question embedding must have 768 dimensions")

    query_vector = Vector(query_embedding)

    with get_db_connection() as conn:
        result = conn.execute(
            """
            SELECT *
            FROM match_document_chunks(
                %s::extensions.vector,
                %s,
                %s
            );
            """,
            (query_vector, match_count, document_id)
        )

        rows = result.fetchall()

    # Convert database tuples into dictionaries
    results = [
        {
            "id": row[0],
            "document_id": str(row[1]),
            "content": row[2],
            "page_number": row[3],
            "similarity": float(row[4])
        }
        for row in rows
    ]

    filtered_results = [
        item for item in results
        if item["similarity"] >= RELEVANCE_THRESHOLD
    ]

    return filtered_results
