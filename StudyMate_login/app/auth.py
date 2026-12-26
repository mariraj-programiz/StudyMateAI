"""Login, registration and per-user access control."""
import os
import re

from flask import (Blueprint, jsonify, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from app.memory.database import get_connection

auth = Blueprint("auth", __name__)
TABLES = ("conversations", "user_memories", "tasks", "document_chunks")


def current_user():
    return session["user_id"]


def query(sql, params=(), write=False):
    connection = get_connection()
    if not connection:
        raise RuntimeError("Database connection failed.")
    cursor = connection.cursor()
    try:
        cursor.execute(sql, params)
        if write:
            connection.commit()
            return cursor.lastrowid
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


@auth.before_app_request
def require_login():
    if request.endpoint in ("auth.login", "static"):
        return None
    if "user_id" not in session:
        if request.path == "/":
            return redirect(url_for("auth.login"))
        return jsonify({"error": "Please log in again."}), 401

    # A user may only open, write to or delete their own conversations.
    conversation_id = (request.view_args or {}).get("conversation_id")
    if request.path == "/chat":
        conversation_id = (request.get_json(silent=True) or {}).get("conversation_id")
    if conversation_id is not None and not query(
            "SELECT 1 FROM conversations WHERE id = %s AND user_id = %s",
            (str(conversation_id), current_user())):
        return jsonify({"error": "Conversation not found"}), 404
    return None


@auth.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        name = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        rows = query("SELECT id, password_hash FROM users WHERE username = %s", (name,))
        user_id = None

        if request.form.get("action") == "register":
            code = os.getenv("SIGNUP_CODE")
            if code and request.form.get("code") != code:
                error = "Wrong signup code."
            elif not re.fullmatch(r"[a-z0-9_]{3,30}", name) or len(password) < 8:
                error = "User ID: 3-30 letters or numbers. Password: 8+ characters."
            elif rows:
                error = "That user ID is taken."
            else:
                user_id = query(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    (name, generate_password_hash(password)), write=True)
        elif rows and check_password_hash(rows[0][1], password):
            user_id = rows[0][0]
        else:
            error = "Wrong user ID or password."

        if user_id:
            session.clear()
            session["user_id"] = user_id
            return redirect("/")
    return render_template("login.html", error=error)


@auth.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
