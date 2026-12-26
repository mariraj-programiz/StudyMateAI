"""Speech to text using Gemini."""
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def transcribe(audio_bytes):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model="gemini-3.7-flash-lite",
        contents=[
            "Transcribe this speech exactly, in the language spoken. "
            "Return only the words. If there is no speech, return nothing.",
            types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
        ],
    )
    return (response.text or "").strip()
