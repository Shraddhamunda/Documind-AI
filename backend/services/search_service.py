from pgvector import Vector
from database import get_db_connection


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

        results = result.fetchall()

    return [
        {
            "id": row[0],
            "document_id": str(row[1]),
            "content": row[2],
            "similarity": float(row[3])
        }
        for row in results
    ]