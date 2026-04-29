# ui/components.py
# ============================================================
# Reusable Streamlit UI components for the Tourism Bot.
# ============================================================

import streamlit as st
from typing import List
from langchain_core.documents import Document


def render_header():
    """Render the main page header."""
    st.markdown("""
    <div class="bot-header">
        <h1>🧭 Local Tourism Bot</h1>
        <p>Your AI-powered cultural guide — hidden gems, local etiquette, transit tips &amp; more</p>
    </div>
    """, unsafe_allow_html=True)


def render_chat_message(role: str, content: str, sources: List[Document] = None):
    """
    Render a single chat message bubble.

    Args:
        role: "user" or "assistant"
        content: Message text (may contain markdown)
        sources: Optional source documents shown under assistant messages
    """
    # Escape HTML special chars in user content to prevent injection
    safe_content = (
        content
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    if role == "user":
        st.markdown(f"""
        <div class="chat-message user">
            <div class="bubble bubble-user">{safe_content}</div>
            <div class="avatar avatar-user">👤</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # For assistant: render markdown via Streamlit natively for bold/lists
        with st.container():
            col1, col2 = st.columns([0.05, 0.95])
            with col1:
                st.markdown(
                    '<div class="avatar avatar-bot" style="margin-top:4px;">🧭</div>',
                    unsafe_allow_html=True,
                )
            with col2:
                st.markdown(
                    f'<div class="bubble bubble-bot">{content}</div>',
                    unsafe_allow_html=True,
                )

        # Sources expander
        if sources:
            render_sources(sources)


def render_sources(sources: List[Document]):
    """
    Render an expandable section with source document excerpts.

    Args:
        sources: List of retrieved Document chunks.
    """
    if not sources:
        return

    with st.expander(f"📚 Sources — {len(sources)} passage(s) retrieved", expanded=False):
        for i, doc in enumerate(sources, 1):
            source_name = doc.metadata.get("source_file", "Unknown source")
            preview = doc.page_content[:300].strip()
            if len(doc.page_content) > 300:
                preview += "..."

            # Escape for safe HTML display
            safe_preview = (
                preview
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )

            st.markdown(f"""
            <div class="source-card">
                <div class="source-label">📄 Source {i} — {source_name}</div>
                {safe_preview}
            </div>
            """, unsafe_allow_html=True)


def render_sidebar_info(num_docs: int = 0):
    """Render index status and tips in the sidebar."""
    st.sidebar.divider()
    st.sidebar.markdown("### 📊 Index Status")

    if num_docs > 0:
        st.sidebar.success(f"✅ {num_docs} document chunks indexed")
    else:
        st.sidebar.warning("⚠️ No documents indexed yet")

    st.sidebar.divider()
    st.sidebar.markdown("""
**💡 Tips**
- Upload your own travel guides (PDF or TXT)
- Click quick action buttons for instant insights
- Use the region selector to focus answers
- Chat history is kept for the whole session
    """)

    st.sidebar.divider()
    st.sidebar.caption("Built with LangChain · ChromaDB · Groq · Streamlit")


def render_welcome_message():
    """Render a welcome screen when chat is empty."""
    st.markdown("""
    <div style="
        text-align: center;
        padding: 3.5rem 2rem;
        opacity: 0.85;
    ">
        <div style="font-size: 3.5rem; margin-bottom: 1rem;">🗺️</div>
        <h3 style="
            font-family: 'Syne', sans-serif;
            font-weight: 600;
            margin-bottom: 0.7rem;
        ">
            Ready to explore?
        </h3>
        <p style="
            font-size: 0.92rem;
            max-width: 500px;
            margin: 0 auto;
            line-height: 1.8;
            opacity: 0.75;
        ">
            Ask me about hidden gems, cultural customs, local food,
            transit tips, and time-of-day experiences.<br>
            <strong>Or click one of the quick action buttons above!</strong>
        </p>
        <div style="margin-top:2rem; display:flex; justify-content:center; gap:1.5rem; flex-wrap:wrap; opacity:0.6; font-size:1.5rem;">
            <span title="Hidden Gems">💎</span>
            <span title="Local Food">🍜</span>
            <span title="Cultural Tips">🙏</span>
            <span title="Transit">🚌</span>
            <span title="Morning">🌅</span>
            <span title="Nightlife">🌃</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ✅ ADDED FUNCTION (FIX FOR YOUR ERROR)
def render_quick_actions():
    """
    Render quick action buttons for common tourism queries.
    Returns the selected query (or None if nothing clicked).
    """
    st.markdown("### ⚡ Quick Actions")

    col1, col2, col3 = st.columns(3)

    query = None

    with col1:
        if st.button("💎 Hidden Gems"):
            query = "Suggest some hidden tourist places nearby"
        if st.button("🍜 Local Food"):
            query = "What are the best local foods to try?"
    with col2:
        if st.button("🙏 Cultural Tips"):
            query = "What cultural etiquette should I follow?"
        if st.button("🚌 Transport"):
            query = "How can I travel locally?"

    with col3:
        if st.button("🌅 Morning Plan"):
            query = "What can I do in the morning here?"
        if st.button("🌃 Night Plan"):
            query = "What are good things to do at night?"

    return query