
from app.chat_history import (
    create_session,
    save_message,
    get_messages
)

session_id = create_session("My First Chat")

if session_id:
    print("Session created:", session_id)

    save_message(session_id, "user", "Hello StudyMate!")

    save_message(
        session_id,
        "assistant",
        "Hello! How can I help you?"
    )

    messages = get_messages(session_id)

    print("\nSaved Conversation:")

    for msg in messages:
        print(msg["role"], ":", msg["message"])

else:
    print("Session creation failed!")
