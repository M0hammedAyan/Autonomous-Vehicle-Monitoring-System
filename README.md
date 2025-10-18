# Autonomous-Vehicle-Monitoring-System — quick start

This is a small persona-driven Car Assistant (Python). It runs two personas (Hadi — technical, Huda — empathic) and supports RAG (retrieval-augmented generation) against files in `docs/`.

This README documents how to run the project in this repository and explains some project-specific runtime fallbacks implemented for local development.

Prerequisites
- Windows PowerShell (the examples below use PowerShell). The repo includes a virtualenv at `chatbot/` configured for Python 3.13.
- Optional: Ollama runtime if you want production-quality embeddings and generation. The code will prefer Ollama if available.

Quick start (recommended)
1. Open PowerShell and change to the repo root:

```powershell
cd "D:\MINI PROJECT\Car Assistent"
```

2a. Activate the repo virtualenv and run:

```powershell
. .\chatbot\Scripts\Activate.ps1
python .\main.py
```

2b. Or run directly with the venv Python without activating the shell:

```powershell
& "D:/MINI PROJECT/Car Assistent/chatbot/Scripts/python.exe" "D:/MINI PROJECT/Car Assistent/main.py"
```

Convenience: run script
- You can also run the included `run.ps1` script which activates the venv and runs the app:

```powershell
.\run.ps1
```

What to expect
- On startup the RAG retriever will scan `docs/` for `.txt` and `.pdf` files and build an in-memory FAISS index. This can take time if `docs/` is large.
- If Ollama + full LangChain embeddings are available in your environment, the code will use them automatically. If not, the project currently falls back to a TF-IDF based embedding adapter (lower semantic quality) and a small local FAISS wrapper so you can run and test offline.

Notes & gotchas
- The FAISS index is in-memory and rebuilt each process start. If you need faster startup, I can add index persistence (save/load) to avoid re-indexing.
- The persona selector lives in `persona_selector.py` and currently contains two `select_persona` definitions; the second one shadows the first. Be careful if you modify it.
- `diagnostics.py` is present but empty.

Recreating the environment on another machine
1. Create a Python 3.13 venv and activate it.
2. Install dependencies. If you want me to create `requirements.txt` from the current venv, I can add it.

Next steps (optional)
- Add `requirements.txt` (pip freeze) so the environment is reproducible.
- Persist FAISS index to disk to speed startup.
- Add basic unit tests for `persona_selector` and `RAGRetriever`.

If you'd like any of the optional items, tell me which one to add and I'll implement it.
