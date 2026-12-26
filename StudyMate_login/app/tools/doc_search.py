"""RAG: extract -> chunk -> embed -> store in MySQL -> retrieve."""
import io
import json
import math
import os

from docx import Document
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pypdf import PdfReader

from app.auth import current_user
from app.database import get_db_connection

load_dotenv()

EMBED_MODEL = "gemini-embedding-2"
CHUNK_SIZE = 1200
OVERLAP = 200


def extract_pages(filename, data):
    """Return [(page_number_or_None, text)]."""
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        reader = PdfReader(io.BytesIO(data))
        return [(i, p.extract_text() or "") for i, p in enumerate(reader.pages, 1)]
    if ext == "docx":
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            lines += [" | ".join(c.text for c in row.cells) for row in table.rows]
        return [(None, "\n".join(lines))]
    if ext == "txt":
        return [(None, data.decode("utf-8", errors="ignore"))]
    raise ValueError("Only PDF, DOCX and TXT files are supported.")


def chunk_pages(pages):
    chunks = []
    for page, text in pages:
        text = " ".join(text.split())
        start = 0
        while start < len(text):
            chunks.append((page, text[start:start + CHUNK_SIZE]))
            if start + CHUNK_SIZE >= len(text):
                break
            start += CHUNK_SIZE - OVERLAP
    return chunks


def embed(texts):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    vectors = []
    for i in range(0, len(texts), 50):
        # One Content per text, so each chunk gets its own vector.
        result = client.models.embed_content(
            model=EMBED_MODEL,
            contents=[types.Content(parts=[types.Part(text=t)])
                      for t in texts[i:i + 50]],
            config=types.EmbedContentConfig(output_dimensionality=768),
        )
        vectors += [e.values for e in result.embeddings]
    if len(vectors) != len(texts):
        raise RuntimeError("Embedding count does not match chunk count.")
    return vectors


def _connect():
    connection = get_db_connection()
    if not connection:
        raise RuntimeError("Database connection failed.")
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document_chunks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            filename VARCHAR(255) NOT NULL,
            page INT NULL,
            content TEXT NOT NULL,
            embedding LONGTEXT NOT NULL
        ) CHARACTER SET utf8mb4
    """)
    return connection, cursor


def add_document(filename, data):
    chunks = chunk_pages(extract_pages(filename, data))
    if not chunks:
        raise ValueError("No readable text found (is it a scanned PDF?).")
    vectors = embed([f"title: {filename} | text: {c}" for _, c in chunks])

    connection, cursor = _connect()
    try:
        # Re-uploading a file replaces its old chunks.
        cursor.execute("DELETE FROM document_chunks WHERE filename = %s AND user_id = %s",
                       (filename, current_user()))
        cursor.executemany(
            "INSERT INTO document_chunks (filename, page, content, embedding, user_id) "
            "VALUES (%s, %s, %s, %s, %s)",
            [(filename, page, text, json.dumps(v), current_user())
             for (page, text), v in zip(chunks, vectors)],
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()
    return len(chunks)


def cosine(a, b):
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return sum(x * y for x, y in zip(a, b)) / norm if norm else 0.0


def search_documents(query: str) -> str:
    """
    Search the user's uploaded documents and return the most relevant passages.

    Args:
        query: The question or topic to look for.
    """
    try:
        connection, cursor = _connect()
        try:
            cursor.execute(
                "SELECT filename, page, content, embedding FROM document_chunks "
                "WHERE user_id = %s", (current_user(),))
            rows = cursor.fetchall()
        finally:
            cursor.close()
            connection.close()

        if not rows:
            return "No documents have been uploaded yet."

        q = embed([f"task: question answering | query: {query}"])[0]
        best = sorted(rows, key=lambda r: cosine(q, json.loads(r[3])),
                      reverse=True)[:5]

        return "\n\n".join(
            f"[Source: {name}{f', page {page}' if page else ''}]\n{content}"
            for name, page, content, _ in best)
    except Exception as error:
        print("Document search error:", error)
        return "Document search failed."
