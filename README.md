# StudyMate AI

A study assistant built with Flask, MySQL and Gemini that answers from your own documents using RAG.

## Features
- Ask questions about PDF, DOCX and TXT files, with sources
- Read and question web pages
- Short, detailed or exam-note summaries
- Voice input
- Flowcharts and mind maps (Mermaid)
- Web search, calculator, task manager and chat memory
- User ID login, with separate chats, documents, tasks and memory for each user
- Chat titles taken from the first question, grouped by date
- Cyber Crimson dark theme with animations and a mobile layout

## Tech stack
Python, Flask, MySQL, Gemini API, HTML, CSS, JavaScript and Mermaid.

## How to use
| Task | Try this |
| --- | --- |
| Ask a document | Attach a file, then "According to my document, what is normalization?" |
| Read a link | "Read <link> and explain it" |
| Summarize | "Make exam notes from unit1.pdf" |
| Diagram | "Draw a flowchart of how RAG works" |
| Voice | Click the mic, speak, then click it again |

## How RAG works here
```mermaid
flowchart TD
    A["Upload file"] --> B["Extract text"] --> C["Split into chunks"]
    C --> D["Create embeddings"] --> E[("MySQL")]
    F["Question"] --> G["Embed question"] --> H["Cosine similarity search"]
    E --> H --> I["Top 5 chunks"] --> J["Gemini answers with source"]
```

## Setup
1. Install Python and MySQL (for example with XAMPP), and create the database: `CREATE DATABASE studymate_ai;`
2. Create a `.env` file:
   ```
   GEMINI_API_KEY=your_key
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=studymate_ai
   SECRET_KEY=a_long_random_text
   SIGNUP_CODE=code_for_new_users
   ```
3. Create the chat (`conversations`, `messages`), `tasks` and `user_memories` tables if you do not have them.
4. `python -m venv venv`, then `venv\Scripts\activate`
5. `pip install -r requirements.txt`
6. `python setup_db.py`
7. `python app.py`, open http://127.0.0.1:5000 and create an account.

## Security
Never commit your `.env` file or share your API key. The free Gemini tier may use your prompts and files to improve Google's products, so avoid private documents.

## Limitations
- Scanned PDFs are not supported (no OCR).
- A user's uploaded documents are available in all of that user's chats.
- Similarity is computed in Python, which suits small collections.
- Login has no rate limiting or password reset; it is meant to run locally.

## Viva questions
**How are passwords stored?** As salted hashes, never as plain text.

**What is RAG?** Retrieving relevant text first, then giving it to the model to answer from.

**Why chunk the text?** So that only the relevant parts are sent to the model.

**Why overlap chunks?** So meaning is not lost at chunk boundaries. Chunks are 1200 characters with 200 overlap.

**What is an embedding?** A list of numbers representing meaning. This project uses `gemini-embedding-2` with 768 dimensions.

**What is cosine similarity?** A measure of how closely two vectors point in the same direction.

**RAG vs fine-tuning?** RAG supplies information at question time; fine-tuning changes the model's weights.

**Why do summaries not use top-5 retrieval?** A summary must cover the whole document.
