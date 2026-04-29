# utils/file_loader.py
# ============================================================
# Handles loading of PDF and TXT documents into LangChain
# Document objects for further processing.
# ============================================================

import os
from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_community.document_loaders import TextLoader, PyPDFLoader


def load_file(file_path: str) -> List[Document]:
    """
    Load a single PDF or TXT file into LangChain Document objects.

    Args:
        file_path: Absolute or relative path to the file.

    Returns:
        List of Document objects with page_content and metadata.

    Raises:
        ValueError: If file extension is unsupported.
        FileNotFoundError: If file does not exist.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = path.suffix.lower()

    if ext == ".txt":
        loader = TextLoader(str(path), encoding="utf-8")
        documents = loader.load()

    elif ext == ".pdf":
        loader = PyPDFLoader(str(path))
        documents = loader.load()

    else:
        raise ValueError(
            f"Unsupported file type: '{ext}'. "
            "Only .txt and .pdf files are supported."
        )

    # Attach filename to metadata for source display
    for doc in documents:
        doc.metadata["source_file"] = path.name

    return documents


def load_directory(directory: str) -> List[Document]:
    """
    Load all PDF and TXT files from a directory.

    Args:
        directory: Path to directory containing documents.

    Returns:
        Combined list of Documents from all files.
    """
    dir_path = Path(directory)
    if not dir_path.exists():
        return []

    all_documents = []
    supported_extensions = {".txt", ".pdf"}

    for file_path in dir_path.iterdir():
        if file_path.suffix.lower() in supported_extensions:
            try:
                docs = load_file(str(file_path))
                all_documents.extend(docs)
            except Exception as e:
                print(f"⚠️  Warning: Could not load {file_path.name}: {e}")

    return all_documents


def load_uploaded_file(uploaded_file, save_dir: str = "./uploaded_docs") -> List[Document]:
    """
    Save a Streamlit UploadedFile to disk and load it.

    Args:
        uploaded_file: Streamlit UploadedFile object.
        save_dir: Directory to save the file temporarily.

    Returns:
        List of Documents from the uploaded file.
    """
    os.makedirs(save_dir, exist_ok=True)

    save_path = os.path.join(save_dir, uploaded_file.name)

    # Write bytes to disk
    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return load_file(save_path)
