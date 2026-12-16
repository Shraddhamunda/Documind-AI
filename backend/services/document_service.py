from database import get_db_connection

def save_document(filename: str, object_key: str):
    with get_db_connection() as conn:
        result = conn.execute(
            """
            INSERT INTO documents (filename, object_key, status)
            VALUES (%s, %s, %s)
            RETURNING id;
            """,
            (filename, object_key, "processed")
        )

        document_id = result.fetchone()[0]

    return document_id



def save_document_chunks(document_id, chunks, embeddings):

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count mismatch")

    with get_db_connection() as conn:
        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):
            conn.execute(
                """
                INSERT INTO document_chunks
                (document_id, chunk_index, content, embedding, page_number)
                VALUES (%s, %s, %s, %s, %s);
                """,
                (
                    document_id,
                    index,
                    chunk["content"],
                    embedding,
                    chunk["page_number"]
                )
            )

    return len(chunks)

