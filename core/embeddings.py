# core/embeddings.py
# ============================================================
# Custom embedding function using TF-IDF + ChromaDB.
#
# WHY: HuggingFace sentence-transformers require downloading
# a ~90MB model. This implementation is:
#   - Zero-download (works fully offline)
#   - No API key required
#   - Fast and lightweight
#   - Plug-in replaceable with HuggingFace if desired
#
# To upgrade to HuggingFace embeddings later, swap this file.
# ============================================================

import numpy as np
from typing import List
from sklearn.feature_extraction.text import TfidfVectorizer
from chromadb import EmbeddingFunction


# Fixed vector dimension — must be consistent across build and load
EMBEDDING_DIM = 512


class LocalTFIDFEmbedding(EmbeddingFunction):
    """
    A lightweight, zero-download embedding function using TF-IDF.

    Compatible with ChromaDB's EmbeddingFunction interface.
    Produces fixed-length float vectors of EMBEDDING_DIM dimensions.
    """

    def __init__(self, dim: int = EMBEDDING_DIM):
        self.dim = dim
        self.vectorizer = TfidfVectorizer(
            max_features=dim,
            ngram_range=(1, 2),       # Unigrams + bigrams for better context
            sublinear_tf=True,         # Log-scale TF for better weighting
            strip_accents="unicode",
            analyzer="word",
            min_df=1,
        )
        self._fitted = False
        self._fit_corpus: List[str] = []

    def _ensure_fitted(self, texts: List[str]):
        """Fit or re-fit the vectorizer with all seen texts."""
        new_texts = [t for t in texts if t not in self._fit_corpus]
        if new_texts or not self._fitted:
            self._fit_corpus.extend(new_texts)
            self.vectorizer.fit(self._fit_corpus)
            self._fitted = True

    def _vectorize(self, texts: List[str]) -> List[List[float]]:
        """Convert texts to fixed-length float vectors."""
        self._ensure_fitted(texts)
        matrix = self.vectorizer.transform(texts).toarray().astype(np.float64)

        # Normalize each vector to unit length (cosine similarity)
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        matrix = matrix / norms

        # Pad or truncate to fixed dimension
        result = []
        for vec in matrix:
            if len(vec) < self.dim:
                vec = np.pad(vec, (0, self.dim - len(vec)))
            result.append(vec[:self.dim].tolist())
        return result

    def __call__(self, input: List[str]) -> List[List[float]]:
        """ChromaDB EmbeddingFunction interface."""
        return self._vectorize(input)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """LangChain Embeddings interface for documents."""
        return self._vectorize(texts)

    def embed_query(self, text: str) -> List[float]:
        """LangChain Embeddings interface for a single query."""
        return self._vectorize([text])[0]


# Module-level singleton — shared across all operations in a session
_embedding_instance: LocalTFIDFEmbedding = None


def get_embeddings() -> LocalTFIDFEmbedding:
    """
    Return the shared singleton embedding instance.

    Singleton ensures the TF-IDF vocabulary stays consistent
    between document indexing and query time.
    """
    global _embedding_instance
    if _embedding_instance is None:
        _embedding_instance = LocalTFIDFEmbedding(dim=EMBEDDING_DIM)
    return _embedding_instance
