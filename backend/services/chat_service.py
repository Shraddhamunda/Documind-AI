from database import get_db_connection
import json


def create_conversation(document_id: str, title: str = "New Conversation"):
    with get_db_connection() as conn:
        result = conn.execute(
            """
            INSERT INTO conversations (document_id, title)
            VALUES (%s, %s)
            RETURNING id, document_id, title, created_at;
            """,
            (document_id, title)
        )

        row = result.fetchone()

    return {
        "id": str(row[0]),
        "document_id": str(row[1]),
        "title": row[2],
        "created_at": row[3].isoformat()
    }


def save_message(
    conversation_id: str,
    role: str,
    content: str,
    sources: list = None
):
    with get_db_connection() as conn:
        result = conn.execute(
            """
            INSERT INTO messages
                (conversation_id, role, content, sources)
            VALUES (%s, %s, %s, %s)
            RETURNING id, conversation_id, role, content, sources, created_at;
            """,
            (
                conversation_id,
                role,
                content,
                json.dumps(sources or [])
            )
        )

        row = result.fetchone()

        conn.execute(
            """
            UPDATE conversations
            SET updated_at = NOW()
            WHERE id = %s;
            """,
            (conversation_id,)
        )

    return {
        "id": row[0],
        "conversation_id": str(row[1]),
        "role": row[2],
        "content": row[3],
        "sources": row[4],
        "created_at": row[5].isoformat()
    }


def get_conversation_history(conversation_id: str):
    with get_db_connection() as conn:
        result = conn.execute(
            """
            SELECT id, role, content, sources, created_at
            FROM messages
            WHERE conversation_id = %s
            ORDER BY created_at ASC, id ASC;
            """,
            (conversation_id,)
        )

        rows = result.fetchall()

    return [
        {
            "id": row[0],
            "role": row[1],
            "content": row[2],
            "sources": row[3],
            "created_at": row[4].isoformat()
        }
        for row in rows
    ]



def get_all_conversations(document_id: str):
    with get_db_connection() as conn:
        result = conn.execute(
            """
            SELECT id, document_id, title, created_at, updated_at
            FROM conversations
            WHERE document_id = %s
            ORDER BY updated_at DESC;
            """,
            (document_id,)
        )

        rows = result.fetchall()

    return [
        {
            "id": str(row[0]),
            "document_id": str(row[1]),
            "title": row[2],
            "created_at": row[3].isoformat(),
            "updated_at": row[4].isoformat()
        }
        for row in rows
    ]



def get_conversation_document_id(conversation_id: str):
    with get_db_connection() as conn:
        result = conn.execute(
            """
            SELECT document_id
            FROM conversations
            WHERE id = %s;
            """,
            (conversation_id,)
        )

        row = result.fetchone()

    if not row:
        return None

    return str(row[0])

