# core/retriever.py
# ============================================================
# Manages the ChromaDB vector store.
# Uses a custom TF-IDF embedding function — zero downloads.
# Handles: building, persisting, and querying the vector DB.
# ============================================================

import os
import uuid
import pickle
from typing import List, Optional
from langchain_core.documents import Document
import chromadb
from chromadb.config import Settings

# Default persistence directories
CHROMA_DIR = "./chroma_db"
EMBEDDING_PICKLE = "./chroma_db/embedding_state.pkl"


def _get_chroma_client(persist_dir: str) -> chromadb.PersistentClient:
    """Create a persistent ChromaDB client."""
    os.makedirs(persist_dir, exist_ok=True)
    return chromadb.PersistentClient(path=persist_dir)


class VectorStore:
    """
    Wraps ChromaDB collection with LangChain-compatible interface.
    Supports add_documents, similarity_search, and as_retriever.
    """

    def __init__(self, collection, embedding_fn):
        self.collection = collection
        self.embedding_fn = embedding_fn

    def add_documents(self, documents: List[Document]):
        """Add LangChain Document objects to the collection."""
        if not documents:
            return

        texts = [doc.page_content for doc in documents]
        metadatas = [doc.metadata for doc in documents]
        ids = [str(uuid.uuid4()) for _ in documents]

        # First fit the embedding on new texts
        embeddings = self.embedding_fn.embed_documents(texts)

        self.collection.add(
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids,
        )

    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        """Return top-k most similar documents to query."""
        query_embedding = self.embedding_fn.embed_query(query)

        count = self.collection.count()
        if count == 0:
            return []

        n_results = min(k, count)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "metadatas"],
        )

        docs = []
        for text, meta in zip(
            results["documents"][0],
            results["metadatas"][0],
        ):
            docs.append(Document(page_content=text, metadata=meta or {}))
        return docs

    def as_retriever(self, k: int = 4):
        """Return a simple retriever object."""
        return Retriever(self, k=k)

    def count(self) -> int:
        return self.collection.count()


class Retriever:
    """Simple retriever wrapper around VectorStore."""

    def __init__(self, vector_store: VectorStore, k: int = 4):
        self.vector_store = vector_store
        self.k = k

    def invoke(self, query: str) -> List[Document]:
        """Retrieve top-k relevant documents for a query."""
        return self.vector_store.similarity_search(query, k=self.k)


def build_vector_store(
    chunks: List[Document],
    embedding_fn,
    persist_dir: str = CHROMA_DIR,
    collection_name: str = "tourism_docs",
) -> VectorStore:
    """
    Build a new ChromaDB vector store from document chunks.

    Args:
        chunks: List of split Document objects.
        embedding_fn: Embedding function instance.
        persist_dir: Directory for ChromaDB persistence.
        collection_name: ChromaDB collection name.

    Returns:
        Populated VectorStore instance.
    """
    client = _get_chroma_client(persist_dir)

    # Delete existing collection to rebuild cleanly
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass

    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    store = VectorStore(collection, embedding_fn)
    store.add_documents(chunks)

    # Persist embedding state (vocabulary) so it survives restarts
    _save_embedding_state(embedding_fn, persist_dir)

    return store


def load_vector_store(
    embedding_fn,
    persist_dir: str = CHROMA_DIR,
    collection_name: str = "tourism_docs",
) -> Optional[VectorStore]:
    """
    Load an existing ChromaDB vector store from disk.

    Returns None if no persisted database exists or is empty.

    Args:
        embedding_fn: Embedding function instance (must match the one used to build).
        persist_dir: Directory where ChromaDB was persisted.
        collection_name: ChromaDB collection name.

    Returns:
        VectorStore or None.
    """
    if not os.path.exists(persist_dir):
        return None
    if not os.listdir(persist_dir):
        return None

    try:
        # Restore embedding vocabulary
        _load_embedding_state(embedding_fn, persist_dir)

        client = _get_chroma_client(persist_dir)
        collection = client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

        store = VectorStore(collection, embedding_fn)
        if store.count() == 0:
            return None
        return store

    except Exception:
        return None


def get_retriever(vector_store: VectorStore, k: int = 4) -> Retriever:
    """Create a Retriever from a VectorStore."""
    return vector_store.as_retriever(k=k)


def retrieve_docs(retriever: Retriever, query: str) -> List[Document]:
    """Run retrieval using the retriever."""
    return retriever.invoke(query)


# ── Embedding state persistence helpers ──────────────────────

def _save_embedding_state(embedding_fn, persist_dir: str):
    """Pickle the TF-IDF vectorizer state to disk."""
    try:
        state = {
            "vectorizer": embedding_fn.vectorizer,
            "fitted": embedding_fn._fitted,
            "fit_corpus": embedding_fn._fit_corpus,
        }
        os.makedirs(persist_dir, exist_ok=True)
        with open(os.path.join(persist_dir, "embedding_state.pkl"), "wb") as f:
            pickle.dump(state, f)
    except Exception:
        pass  # Non-critical — vocabulary rebuilt on next run


def _load_embedding_state(embedding_fn, persist_dir: str):
    """Restore TF-IDF vectorizer state from disk."""
    state_path = os.path.join(persist_dir, "embedding_state.pkl")
    if not os.path.exists(state_path):
        return
    try:
        with open(state_path, "rb") as f:
            state = pickle.load(f)
        embedding_fn.vectorizer = state["vectorizer"]
        embedding_fn._fitted = state["fitted"]
        embedding_fn._fit_corpus = state["fit_corpus"]
    except Exception:
        pass  # If state is corrupted, it will be rebuilt
