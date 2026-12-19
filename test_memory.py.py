
from app.memory.chat_memory import (
    create_conversation,
    save_message,
    get_messages,
    get_conversations
)

# Create conversation
chat_id = create_conversation("My First Chat")

print("Conversation ID:", chat_id)

# Save messages
if chat_id:
    save_message(chat_id, "user", "Hello StudyMate AI")
    save_message(chat_id, "assistant", "Hello! How can I help you?")

    # Retrieve messages
    print("\nChat Messages:")

    for message in get_messages(chat_id):
        print(message)

    # Retrieve conversations
    print("\nAll Conversations:")

    for conversation in get_conversations():
        print(conversation)
