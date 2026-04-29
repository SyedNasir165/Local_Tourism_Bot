# core/rag_pipeline.py
# ============================================================
# Main RAG (Retrieval-Augmented Generation) pipeline.
#
# Flow:
#   User Query
#     → Embed query with TF-IDF
#     → Similarity search in ChromaDB
#     → Retrieve top-k relevant document chunks
#     → Build prompt with context
#     → LLM generates culturally aware response
#     → Return answer + source documents
# ============================================================

import os
os.environ["HF_HOME"] = "./hf_cache"

from typing import List, Tuple, Optional
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate

from core.embeddings import get_embeddings
from core.llm_client import get_llm
from core.retriever import (
    build_vector_store,
    load_vector_store,
    get_retriever,
    retrieve_docs,
)
from utils.file_loader import load_directory, load_uploaded_file
from utils.text_splitter import split_documents


# ============================================================
# System Prompt — Cultural Tourism Expert Persona
# ============================================================
SYSTEM_PROMPT = """You are a hyper-local cultural tourism expert and travel guide assistant.
Your knowledge is deeply rooted in local culture, hidden gems, practical travel wisdom, and authentic experiences.

Core responsibilities:
- Recommend HIDDEN GEMS and off-the-beaten-path spots, not just mainstream attractions
- Provide culturally sensitive and respectful etiquette tips (dress code, behavior, customs)
- Give practical transit advice (local buses, metro, autos, walking routes)
- Suggest time-of-day optimized tips (morning vs evening experiences)
- Share authentic local food recommendations from street-level to traditional
- Answer honestly when information is not available in your documents

Personality:
- Warm, knowledgeable, and enthusiastic about local culture
- Practical and detail-oriented — real tips, not generic advice
- Culturally respectful and inclusive

Use the provided context to answer. If the answer is not in the context, use your general knowledge
but clearly state: "Based on general knowledge (not from uploaded guides):"

Context from local tourism documents:
{context}

Conversation history is provided for context — refer to it naturally.
"""

HUMAN_TEMPLATE = "{question}"


class RAGPipeline:
    """
    Encapsulates the full RAG pipeline for the Local Tourism Bot.

    Handles:
    - Document loading and indexing
    - Vector store management (build/load)
    - Query answering with source attribution
    """

    def __init__(self, model_name: str = "llama-3.1-8b-instant"):
        self.embeddings = get_embeddings()
        self.llm = get_llm(model=model_name)
        self.vector_store = None
        self.retriever = None
        self._is_ready = False

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", HUMAN_TEMPLATE),
        ])

    def initialize_from_directory(self, directory: str = "./data/sample_docs") -> int:
        """
        Load all documents from a directory and build vector store.

        Returns:
            Number of document chunks indexed.
        """
        documents = load_directory(directory)
        if not documents:
            return 0

        chunks = split_documents(documents)

        # Try loading existing store first
        existing = load_vector_store(self.embeddings)
        if existing:
            existing.add_documents(chunks)
            self.vector_store = existing
        else:
            self.vector_store = build_vector_store(chunks, self.embeddings)

        self.retriever = get_retriever(self.vector_store)
        self._is_ready = True
        return len(chunks)

    def add_uploaded_file(self, uploaded_file) -> int:
        """
        Process and index a Streamlit-uploaded file.

        Returns:
            Number of new chunks added.
        """
        documents = load_uploaded_file(uploaded_file)
        chunks = split_documents(documents)

        if self.vector_store is None:
            self.vector_store = build_vector_store(chunks, self.embeddings)
        else:
            self.vector_store.add_documents(chunks)

        self.retriever = get_retriever(self.vector_store)
        self._is_ready = True
        return len(chunks)

    def query(
        self,
        question: str,
        chat_history: Optional[List[dict]] = None,
    ) -> Tuple[str, List[Document]]:
        """
        Answer a user question using RAG.

        Returns:
            Tuple of (answer_text, source_documents)
        """
        if not self._is_ready:
            return (
                "⚠️ No documents loaded yet. Please upload a PDF or TXT file using the sidebar, "
                "or make sure the `data/sample_docs/` folder contains files.",
                [],
            )

        # Step 1: Retrieve relevant document chunks
        source_docs = retrieve_docs(self.retriever, question)

        # Step 2: Build context string
        if source_docs:
            context = "\n\n---\n\n".join([doc.page_content for doc in source_docs])
        else:
            context = "No specific local guide information found for this query."

        # Step 3: Build full question with optional history
        full_question = question
        if chat_history and len(chat_history) > 0:
            recent = chat_history[-8:]  # Last 4 exchanges
            history_text = "\n".join(
                [f"{msg['role'].capitalize()}: {msg['content']}" for msg in recent]
            )
            full_question = (
                f"Previous conversation:\n{history_text}\n\n"
                f"Current question: {question}"
            )

        # Step 4: Build prompt
        final_prompt = self.prompt.invoke({
            "context": context,
            "question": full_question,
        })

        # Step 5: Get LLM response
        response = self.llm.invoke(final_prompt)
        return response.content, source_docs

    @property
    def is_ready(self) -> bool:
        return self._is_ready
