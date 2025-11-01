# rag_store.py
import os
from typing import List

import PyPDF2

from typing import Iterator
try:
    from langchain.vectorstores import FAISS
except Exception:
    FAISS = None

# FAISS may not be available in some environments (notably plain Windows installs).
# Try to import it, but fall back to None and allow a numpy-based search implementation.
try:
    import faiss
except Exception:
    faiss = None

class _LocalFAISSIndex:
    """A tiny FAISS index wrapper that stores vectors and documents and performs similarity search.
    Returns LangChain-like Document objects on search.
    """
    def __init__(self, vectors, documents):
        # vectors: list or numpy array of shape (n, d)
        self.vectors = np.asarray(vectors).astype('float32')
        self.documents = documents
        # dimension
        self.d = self.vectors.shape[1] if len(self.vectors.shape) > 1 else 1

        # If faiss is available, use it for fast nearest-neighbor search.
        # Otherwise we'll fall back to a simple numpy-based L2 search (slower but pure-python).
        if faiss is not None:
            try:
                self.index = faiss.IndexFlatL2(self.d)
                self.index.add(self.vectors)
                self._use_faiss = True
            except Exception:
                # If faiss import succeeded but building the index fails for some reason,
                # fall back to numpy search.
                self.index = None
                self._use_faiss = False
        else:
            self.index = None
            self._use_faiss = False

    def similarity_search(self, query_vector, k=3):
        q = np.asarray(query_vector).astype('float32').reshape(1, -1)
        results = []
        if self._use_faiss and self.index is not None:
            D, I = self.index.search(q, k)
            for idx in I[0]:
                if idx < 0 or idx >= len(self.documents):
                    continue
                results.append(self.documents[idx])
            return results

        # Numpy fallback: compute L2 distances and return top-k
        # This is O(n * d) per query but doesn't require external native deps.
        # Handle edge cases: empty vectors
        if self.vectors.size == 0:
            return []
        # compute squared L2 distances
        diff = self.vectors - q
        dists = np.sum(diff * diff, axis=1)
        # get top-k smallest distances
        k = min(k, len(dists))
        idxs = np.argpartition(dists, k - 1)[:k]
        # sort the returned indices by distance
        idxs = idxs[np.argsort(dists[idxs])]
        for idx in idxs:
            results.append(self.documents[int(idx)])
        return results

try:
    from langchain.embeddings import OllamaEmbeddings
except Exception:
    OllamaEmbeddings = None

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

class _TfidfEmbeddingsAdapter:
    """Fallback embeddings adapter that mimics LangChain embeddings interface.
    It computes dense TF-IDF vectors for a batch of texts.
    """
    def __init__(self):
        self.vectorizer = TfidfVectorizer()

    def embed_documents(self, texts):
        try:
            X = self.vectorizer.fit_transform(texts)
        except ValueError:
            # This can happen when all documents are empty or contain only stop-words.
            # Return zero vectors with dimension 1 as a safe fallback.
            return [np.zeros(1, dtype=np.float32) for _ in texts]
        # Convert to dense float32 numpy vectors
        return [np.asarray(row.todense()).astype(np.float32).ravel() for row in X]

    def embed_query(self, text: str):
        try:
            v = self.vectorizer.transform([text])
        except Exception:
            # If vectorizer has no vocabulary yet or transform fails, return zero vector
            return np.zeros(1, dtype=np.float32)
        arr = np.asarray(v.todense()).astype(np.float32).ravel()
        # If the result is empty (possible when vocabulary is empty), return a single zero
        if arr.size == 0:
            return np.zeros(1, dtype=np.float32)
        return arr
try:
    from langchain.schema import Document
except Exception:
    from dataclasses import dataclass, field
    from typing import Dict

    @dataclass
    class Document:
        page_content: str
        metadata: Dict = field(default_factory=dict)

class RAGRetriever:
    """
    Loads all TXT and PDF documents from a 'docs/' folder,
    splits them into chunks, embeds them, and provides similarity search.
    """
    def __init__(self, docs_path="docs", embedding_model="llama3.2:3b"):
        self.docs_path = docs_path
        # Prefer OllamaEmbeddings when available, otherwise fall back to TF-IDF adapter
        if OllamaEmbeddings is not None:
            self.embedding_model = OllamaEmbeddings(model=embedding_model)
            self._use_langchain_embeddings = True
        else:
            self.embedding_model = _TfidfEmbeddingsAdapter()
            self._use_langchain_embeddings = False
        self.vectorstore = None
        self.load_documents()

    def load_documents(self):
        all_docs: List[Document] = []

        # Walk through all files and subfolders in docs/
        for root, dirs, files in os.walk(self.docs_path):
            for fname in files:
                file_path = os.path.join(root, fname)
                try:
                    if fname.lower().endswith(".txt"):
                        with open(file_path, "r", encoding="utf-8") as f:
                            text = f.read()
                        docs = [Document(page_content=text, metadata={})]

                    elif fname.lower().endswith(".pdf"):
                        # Read PDF text using PyPDF2
                        reader = PyPDF2.PdfReader(file_path)
                        pages = []
                        for p in reader.pages:
                            try:
                                pages.append(p.extract_text() or "")
                            except Exception:
                                pages.append("")
                        # Create one Document per page to keep chunking sensible
                        docs = [Document(page_content=pg, metadata={}) for pg in pages if pg]

                    else:
                        continue
                except Exception:
                    # Skip files we can't read
                    continue

                # Add source filename to metadata
                for d in docs:
                    d.metadata['source'] = fname

                all_docs.extend(docs)

        # Split documents into smaller chunks (local splitter to avoid heavy langchain dependency)
        def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 50) -> Iterator[str]:
            start = 0
            length = len(text)
            if length == 0:
                return
            while start < length:
                end = min(start + chunk_size, length)
                yield text[start:end]
                start = max(end - overlap, end)

        split_docs: List[Document] = []
        for d in all_docs:
            for chunk in chunk_text(d.page_content, chunk_size=1000, overlap=50):
                split_docs.append(Document(page_content=chunk, metadata=d.metadata.copy()))

        # Embed into FAISS. If we have a LangChain embeddings object, use from_documents.
        texts = [d.page_content for d in split_docs]
        vectors = self.embedding_model.embed_documents(texts) if not self._use_langchain_embeddings else None

        if FAISS is not None and self._use_langchain_embeddings:
            self.vectorstore = FAISS.from_documents(split_docs, self.embedding_model)
        else:
            # Build local FAISS index using vectors (TF-IDF fallback)
            if vectors is None:
                # If using langchain embeddings but FAISS class unavailable, try to compute vectors via embedding_model
                vectors = [self.embedding_model.embed_documents([t])[0] for t in texts]
            try:
                arr = np.vstack(vectors).astype('float32')
            except Exception:
                arr = np.array(vectors, dtype='float32')
            self.vectorstore = _LocalFAISSIndex(arr, split_docs)

    def retrieve(self, query, k=3):
        """
        Perform similarity search for a query.
        Returns top-k relevant document chunks.
        """
        if not self.vectorstore:
            raise ValueError("No documents loaded in vectorstore")
        # If we're using the local FAISS wrapper, we need to embed the query to a vector first
        if isinstance(self.vectorstore, _LocalFAISSIndex):
            # embed the query using the available embedding model
            try:
                if self._use_langchain_embeddings:
                    # Some embeddings expose embed_query, fallback to embed_documents
                    try:
                        qvec = self.embedding_model.embed_query(query)
                    except Exception:
                        qvec = self.embedding_model.embed_documents([query])[0]
                else:
                    qvec = self.embedding_model.embed_query(query)
            except Exception:
                raise RuntimeError("Failed to embed query for local FAISS search")
            return self.vectorstore.similarity_search(qvec, k=k)

        # Otherwise, delegate to the vectorstore which may accept text queries
        try:
            return self.vectorstore.similarity_search(query, k=k)
        except Exception:
            # As a fallback, try to compute a vector and use vector-based search if supported
            try:
                qvec = (self.embedding_model.embed_query(query)
                        if hasattr(self.embedding_model, 'embed_query')
                        else self.embedding_model.embed_documents([query])[0])
                # try similarity_search_by_vector if available
                if hasattr(self.vectorstore, 'similarity_search_by_vector'):
                    return self.vectorstore.similarity_search_by_vector(qvec, k=k)
            except Exception:
                pass
            raise
