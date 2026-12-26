
import os

from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify

from app.agents.assistant import (
    run_assistant,
    clear_chat_session
)

from app.tools.doc_search import add_document

from app.tools.transcriber import transcribe

from app.memory.chat_memory import (
    create_conversation,
    save_message,
    get_messages,
    get_conversations,
    delete_conversation
)

load_dotenv()

from app.auth import auth

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.config.update(SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE") == "1")
app.register_blueprint(auth)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB uploads


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/conversations", methods=["GET"])
def conversations():
    return jsonify(get_conversations())


@app.route("/conversations", methods=["POST"])
def new_conversation():
    conversation_id = create_conversation()

    if not conversation_id:
        return jsonify({"error": "Could not create conversation"}), 500

    return jsonify({"id": conversation_id})


@app.route("/conversations/<int:conversation_id>", methods=["GET"])
def conversation_history(conversation_id):
    messages = get_messages(conversation_id)

    formatted_messages = [
        {
            "role": role,
            "message": message
        }
        for role, message, created_at in messages
    ]

    return jsonify({
        "id": conversation_id,
        "messages": formatted_messages
    })


@app.route("/conversations/<int:conversation_id>", methods=["DELETE"])
def remove_conversation(conversation_id):
    success = delete_conversation(conversation_id)

    if success:
        clear_chat_session(conversation_id)
        return jsonify({"message": "Conversation deleted"})

    return jsonify({"error": "Conversation not found"}), 404


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")

    if not file or not file.filename:
        return jsonify({"error": "No file selected"}), 400

    try:
        count = add_document(file.filename[-255:], file.read())
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception as error:
        print("Upload error:", error)
        return jsonify({"error": "Could not process the file"}), 500

    return jsonify({"message": f"{file.filename} added ({count} chunks)"})


@app.route("/transcribe", methods=["POST"])
def transcribe_audio():
    audio = request.files.get("audio")

    if not audio:
        return jsonify({"error": "No audio received"}), 400

    try:
        return jsonify({"text": transcribe(audio.read())})
    except Exception as error:
        print("Transcription error:", error)
        return jsonify({"error": "Could not understand the audio"}), 500


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}

    user_message = data.get("message", "").strip()
    conversation_id = data.get("conversation_id")

    if not user_message or not conversation_id:
        return jsonify({"error": "Message and conversation ID are required"}), 400

    try:
        conversation_id = int(conversation_id)
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid conversation ID"}), 400

    if conversation_id <= 0:
        return jsonify({"error": "Invalid conversation ID"}), 400

    if not save_message(conversation_id, "user", user_message):
        return jsonify({"error": "Could not save user message"}), 500

    response = run_assistant(user_message, conversation_id)

    if not save_message(conversation_id, "assistant", response):
        return jsonify({"error": "Could not save assistant response"}), 500

    return jsonify({
        "response": response,
        "conversation_id": conversation_id
    })


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=5000,
        debug=False
    )
