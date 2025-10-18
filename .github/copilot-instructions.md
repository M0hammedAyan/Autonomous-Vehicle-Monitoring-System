## Quick orientation for AI coding agents

This project is a small, persona-driven Car Assistant written in Python. The goal of this file is to give you the exact, discoverable facts an AI coder needs to make safe, useful edits quickly.

Key ideas (big picture)
- The interactive entrypoints are `main.py` and `assistant.py` — both wire together two personas and a RAG retriever.
- Personas: `personas/Hadi.py` (technical) and `personas/Huda.py` (empathic). Each exposes a PROMPT template and a NAME constant that drive responses.
- Core LLM wrapper: `assistant_core.py` defines `ChatBot` which constructs a LangChain-style prompt -> model chain using `OllamaLLM` and `ChatPromptTemplate` and provides `respond()` and `respond_with_rag()`.
- RAG: `rag_store.py` loads `.txt` and `.pdf` from `docs/`, splits documents, embeds them with `OllamaEmbeddings`, and stores embeddings in an in-memory FAISS vectorstore. `RAGRetriever.retrieve(query, k)` returns the top-k chunks.
- Persona selection: `persona_selector.py` contains the keyword-based logic used by the UI. Note: the file defines `select_persona` twice — the latter definition overrides the first (see "gotchas").

Where integrations live
- Ollama (local or remote runtime) is used for both embedding and generation: model names like `llama3.2:3b` appear in code. Expect Ollama to be required at runtime.
- LangChain is used for loaders, text-splitting, embeddings, and FAISS vectorstore (so `langchain`, `faiss`/`faiss-cpu`, and Ollama bindings are required).
- `docs/` is the content source for RAG (mix of `.txt` and `.pdf`). The retriever adds `d.metadata['source'] = filename` — use that to create source citations.

Developer workflow & commands
- Python runtime: code and the virtualenv in `chatbot/` indicate Python 3.13. Use that venv for reproducible runs.
- Typical dev run (PowerShell):

```powershell
# activate the workspace venv
.
chatbot\Scripts\Activate.ps1

# run the assistant
python .\main.py
```

- Note: The FAISS index is built at `RAGRetriever.load_documents()` each time the retriever is instantiated. Expect startup cost — heavy CPU / memory usage when `docs/` is large.

Project-specific conventions & examples
- Prompts: persona prompt templates are full ChatPromptTemplate strings; preserve placeholder names `{context}` and `{question}` when editing (assistant_core passes these exact keys to `chain.invoke`).
- Example: `assistant_core.ChatBot.respond_with_rag(user_input, retriever)` does:
  - call `retriever.retrieve(user_input, k)`
  - concatenates retrieved chunks into `context_text` with `[{source}]` metadata
  - calls `self.chain.invoke({"context": context_text, "question": user_input})`
- RAG metadata: the retriever sets `d.metadata['source'] = filename`. Agents should use that key when adding citations.

Gotchas and things to watch for
- Duplicate function definition: `persona_selector.py` defines `select_persona` twice; the second (simpler) definition shadowing the first is the one actually used. If you modify selection logic, update the active function only or remove the duplicate.
- In-memory FAISS: index is not persisted on disk — changing embedding model or code will rebuild indexes and may be slow. Consider adding a persisted index or a cache if you modify embeddings or documents.
- `diagnostics.py` exists but is empty — avoid assuming diagnostics or telemetry hooks are present.
- The code assumes `chain.invoke({...})` will accept `context` and `question` keys; keep those keys when changing prompt shapes or prompt templates.

Guidance for automated edits
- Small changes to prompts or persona wording: edit `personas/*.py`. Keep the exported names `HADI_PROMPT`, `HADI_NAME`, `HUDA_PROMPT`, `HUDA_NAME` intact.
- Changes to RAG behavior: update `rag_store.py`. If you change chunk sizes, embedding model, or vectorstore type, update startup expectations and note to rebuild index on next run.
- Tests: there are no test files. If you add tests, prefer small unit tests that validate:
  - `persona_selector.select_persona()` behavior for a few example inputs
  - `RAGRetriever.retrieve()` returns expected number of documents for a canned query (mock or tiny docs folder)

If something is not discoverable here
- Check `chatbot/Scripts/` for the venv/activation that the maintainer likely uses.
- Ask the maintainer whether Ollama runs locally or via a service endpoint before changing models/embedding code.

If you edited this file: please ask the user whether they want
- adding a persisted FAISS example (small change), or
- a unit-test scaffold for `persona_selector` and `rag_store` (larger change).

---
Please review for missing local workflow details (CI, host for Ollama). I can iterate the file if you want the file to include example unit tests or a persisted-index recipe.
