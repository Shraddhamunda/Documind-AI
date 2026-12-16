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


def get_all_documents():
    with get_db_connection() as conn:
        result = conn.execute("""
            SELECT id, filename, object_key, status, created_at
            FROM documents
            ORDER BY created_at DESC;
        """)

        rows = result.fetchall()

    documents = [
        {
            "id": str(row[0]),
            "filename": row[1],
            "object_key": row[2],
            "status": row[3],
            "created_at": row[4].isoformat() if row[4] else None
        }
        for row in rows
    ]

    return documents


def get_document_by_id(document_id: str):
    with get_db_connection() as conn:
        result = conn.execute(
            """
            SELECT id, filename, object_key, status, created_at
            FROM documents
            WHERE id = %s;
            """,
            (document_id,)
        )

        row = result.fetchone()

    if not row:
        return None

    return {
        "id": str(row[0]),
        "filename": row[1],
        "object_key": row[2],
        "status": row[3],
        "created_at": row[4].isoformat() if row[4] else None
    }

def delete_document(document_id: str):
    with get_db_connection() as conn:
        result = conn.execute(
            """
            DELETE FROM documents
            WHERE id = %s
            RETURNING object_key;
            """,
            (document_id,)
        )

        row = result.fetchone()

    if not row:
        return None

    return row[0]

