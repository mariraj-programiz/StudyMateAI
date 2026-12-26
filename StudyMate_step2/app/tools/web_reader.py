"""RAG over a web page: fetch -> chunk -> embed -> retrieve (not stored)."""
import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from app.tools.doc_search import chunk_pages, cosine, embed

MAX_BYTES = 2 * 1024 * 1024


def is_public_url(url):
    """Block localhost and private network addresses."""
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return False
    addresses = socket.getaddrinfo(parts.hostname, None)
    return all(ipaddress.ip_address(a[4][0]).is_global for a in addresses)


def fetch_text(url):
    for _ in range(5):  # follow redirects, checking each one
        if not is_public_url(url):
            raise ValueError("That address is not allowed.")
        with requests.get(url, timeout=15, stream=True, allow_redirects=False,
                          headers={"User-Agent": "Mozilla/5.0 StudyMateAI"}) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers["Location"])
                continue
            r.raise_for_status()
            if "text/" not in r.headers.get("Content-Type", ""):
                raise ValueError("Only normal web pages can be read.")
            data = b""
            for block in r.iter_content(65536):
                data += block
                if len(data) >= MAX_BYTES:
                    break
        soup = BeautifulSoup(data, "html.parser")
        for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
            tag.decompose()
        return soup.get_text(" ", strip=True)
    raise ValueError("Too many redirects.")


def read_webpage(url: str, question: str) -> str:
    """
    Read a web page and return the passages most relevant to a question.

    Args:
        url: Full web address starting with http or https.
        question: What the user wants to know from the page.
    """
    try:
        chunks = [text for _, text in chunk_pages([(None, fetch_text(url))])][:100]
        if not chunks:
            return "No readable text was found on that page."

        vectors = embed([f"title: {url} | text: {c}" for c in chunks])
        q = embed([f"task: question answering | query: {question}"])[0]
        ranked = sorted(zip(chunks, vectors), key=lambda p: cosine(q, p[1]),
                        reverse=True)[:5]

        return f"[Source: {url}]\n" + "\n\n".join(c for c, _ in ranked)
    except ValueError as error:
        return f"Could not read the page: {error}"
    except Exception as error:
        print("Web reader error:", error)
        return "Could not read the page."
