from services.chat_service import (
    create_conversation,
    save_message,
    get_conversation_history,
    get_all_conversations
)

# Use an existing document UUID from your documents table
document_id = "c028c6a8-6422-4e16-91c7-b67c0eb02810"

conversation = create_conversation(document_id)
print("Conversation:", conversation)

conversation_id = conversation["id"]

save_message(conversation_id, "user", "What is this document about?")
save_message(
    conversation_id,
    "assistant",
    "This document discusses its main subject.",
    sources=[{"page_number": 1, "similarity": 0.85}]
)

print("History:", get_conversation_history(conversation_id))
print("All conversations:", get_all_conversations(document_id))