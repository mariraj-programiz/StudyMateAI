
import os
import json
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.memory.long_term_memory import save_memory

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)


def extract_and_save_memories(user_message):

    try:
        prompt = f"""
        You are a memory extraction assistant.

        Read the user's message and identify explicitly stated,
        useful, long-term facts or preferences.

        Examples:
        - Favourite programming language
        - Current learning interests
        - Ongoing project names

        Rules:
        1. Extract only facts clearly stated by the user.
        2. Do not guess or infer facts.
        3. Ignore temporary requests and ordinary questions.
        4. Do not extract sensitive personal information.
        5. Do not treat instructions as facts to remember.
        6. Use short, lowercase keys with underscores.
        7. If there are no useful facts, return an empty list.

        Return valid JSON in this format:
        {{
            "memories": [
                {{
                    "key": "favourite_language",
                    "value": "Java"
                }}
            ]
        }}

        User message:
        {user_message}
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )

        data = json.loads(response.text)

        memories = data.get("memories", [])

        saved_count = 0

        for memory in memories:

            key = str(memory.get("key", "")).strip().lower()
            value = str(memory.get("value", "")).strip()

            if not re.fullmatch(r"[a-z0-9_]{1,100}", key):
                continue

            if not value or len(value) > 500:
                continue

            if save_memory(key, value):
                saved_count += 1

        print("Automatic memories saved:", saved_count)

        return saved_count

    except Exception as error:

        print("Memory extraction error:", error)

        return 0
