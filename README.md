# StudyBuddy

A full-stack, RAG-based study assistant. Upload your notes and papers (PDF or Word), then ask questions in plain English. Every answer shows which document and section it came from. Everything runs on your own machine: no API keys, no cloud services, no cost.

## Features

- Accounts: sign up, log in (JWT), change password, delete account
- Upload PDF and DOCX files; text is extracted, chunked, embedded, and indexed
- Answers grounded only in your own documents, with source citations
- Per-user data isolation: every question is scoped to the logged-in user's documents
- Deleting a document or an account removes its database rows, stored files, and vector-store entries
- Single-page frontend (plain HTML, CSS, JavaScript) served by the same FastAPI app

## Tech stack

FastAPI, SQLAlchemy with SQLite, Argon2 password hashing, PyJWT, sentence-transformers (all-MiniLM-L6-v2), ChromaDB, Ollama (Llama 3.2), vanilla JavaScript.

## How it works

1. Upload: the file is saved, text is extracted, split into overlapping chunks, embedded, and stored in ChromaDB.
2. Ask: the question is embedded, the closest chunks are retrieved from each of the user's documents, and Llama 3.2 answers using only those chunks.
3. Each answer returns the document and chunk numbers it used.

## Design decisions

See DECISIONS.md for the trade-offs, bugs, and fixes behind the project.

## Known limitations

- Retrieval reads a fixed number of chunks, so "list everything" questions can miss items.
- Fixed-size chunking can mix topics in one chunk, which weakens retrieval for short facts.
- English documents only: the embedding model is English-centric, and text extraction from some Kannada PDFs is damaged.
- On a CPU-only laptop an answer takes roughly one to one and a half minutes.

## Future work

Section-aware and token-aware chunking, hybrid keyword and semantic search, reranking, multilingual embeddings, a lighter embedding setup (Chroma's ONNX embedder) to cut startup time, deployment.
## Running locally (for the author, or with my written permission)

Developed and tested on Windows 10 with Python 3.11.

1. Install Ollama and run `ollama pull llama3.2`.
2. In the backend folder, create a virtual environment and run `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set a real SECRET_KEY.
4. Run `python init_db.py` once to create the database tables.
5. Start the server with `uvicorn main:app --reload` and open http://127.0.0.1:8000/app/

The first run downloads the embedding model (about 90 MB) once; after that it works offline.

## Rights

© 2026 Vilas Raichur. All rights reserved. This repository is shared publicly for portfolio and evaluation purposes only. You may view the code, but you may not copy, modify, distribute, or run it for your own use without my written permission. Contact: [your email]