# utils/text_splitter.py
# ============================================================
# Splits loaded Document objects into smaller chunks
# so they fit within embedding model and LLM context limits.
# ============================================================

from typing import List
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(
    documents: List[Document],
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> List[Document]:
    """
    Split a list of Documents into smaller overlapping chunks.

    Overlap ensures that context is not lost at chunk boundaries.

    Args:
        documents: List of LangChain Document objects.
        chunk_size: Maximum number of characters per chunk.
        chunk_overlap: Characters of overlap between adjacent chunks.

    Returns:
        List of smaller Document chunks with preserved metadata.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        # Split on paragraphs, then sentences, then words, then characters
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = splitter.split_documents(documents)
    return chunks
