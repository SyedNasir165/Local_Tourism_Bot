# app.py
# ============================================================
# Local Tourism Bot — Main Streamlit Application
#
# Run with:
#   streamlit run app.py
# ============================================================

import os
os.environ["HF_HOME"] = "./hf_cache"

import streamlit as st

# ── MUST be the very first Streamlit call ─────────────────────
st.set_page_config(
    page_title="Local Tourism Bot",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

from dotenv import load_dotenv
load_dotenv()

from core.rag_pipeline import RAGPipeline
from ui.styles import get_theme_css
from ui.components import (
    render_header,
    render_chat_message,
    render_quick_actions,
    render_sidebar_info,
    render_welcome_message,
)


# ─────────────────────────────────────────────────────────────
# SESSION STATE — all state lives here, survives reruns
# ─────────────────────────────────────────────────────────────
def init_session_state():
    defaults = {
        "chat_history":          [],
        "theme":                 "dark",
        "selected_region":       "Bangalore",
        "num_chunks":            0,
        "uploaded_files":        set(),
        "pipeline_initialized":  False,
        "pending_query":         None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()


# ─────────────────────────────────────────────────────────────
# PIPELINE — cached so it is created only once per session
# ─────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def get_pipeline() -> RAGPipeline:
    return RAGPipeline(model_name="llama-3.1-8b-instant")


def ensure_pipeline_ready() -> RAGPipeline:
    """Initialize pipeline and auto-index sample docs on first run."""
    pipeline = get_pipeline()

    if not st.session_state.pipeline_initialized:
        sample_dir = "./data/sample_docs"
        if os.path.exists(sample_dir) and os.listdir(sample_dir):
            with st.spinner("🗂️ Indexing travel guides — please wait..."):
                try:
                    n = pipeline.initialize_from_directory(sample_dir)
                    st.session_state.num_chunks = n
                except Exception as e:
                    st.error(f"❌ Failed to load sample documents: {e}")
        st.session_state.pipeline_initialized = True

    return pipeline


# ─────────────────────────────────────────────────────────────
# CHAT LOGIC
# ─────────────────────────────────────────────────────────────
def handle_query(query: str, pipeline: RAGPipeline):
    """Process a query, append to chat history, call RAG pipeline."""
    query = query.strip()
    if not query:
        return

    # Add region prefix so LLM knows context
    region = st.session_state.selected_region
    if region and region != "Custom / Upload":
        display_query = query
        llm_query = f"You are a local tourism expert. Answer ONLY about {region}. {query}"   # ✅ UPDATED LINE
    else:
        display_query = query
        llm_query = query

    # Append user message
    st.session_state.chat_history.append({
        "role": "user",
        "content": display_query,
        "sources": [],
    })

    history_for_llm = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.chat_history[:-1]
    ]

    try:
        answer, sources = pipeline.query(
            question=llm_query,
            chat_history=history_for_llm,
        )
    except Exception as e:
        answer = (
            f"⚠️ **Error processing your question.**\n\n"
            f"Details: `{str(e)}`\n\n"
            "Please check:\n"
            "- Your `GROQ_API_KEY` is set correctly in `.env`\n"
            "- You have an internet connection\n"
            "- The Groq service is reachable"
        )
        sources = []

    st.session_state.chat_history.append({
        "role": "assistant",
        "content": answer,
        "sources": sources,
    })


# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────
def render_sidebar(pipeline: RAGPipeline):
    with st.sidebar:

        st.markdown("""
        <div style="text-align:center;padding:1rem 0 0.5rem;">
            <div style="font-size:2.4rem;">🧭</div>
            <h2 style="margin:0;font-size:1.2rem;font-weight:700;">Tourism Bot</h2>
            <p style="font-size:0.76rem;color:#888;margin:0.2rem 0 0;">
                Your hyper-local AI guide
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        # ── Theme ─────────────────────────────────────────────
        st.markdown("### 🎨 Theme")
        theme_choice = st.radio(
            "theme_radio",
            options=["🌙 Dark", "☀️ Light"],
            index=0 if st.session_state.theme == "dark" else 1,
            horizontal=True,
            label_visibility="collapsed",
        )
        new_theme = "dark" if "Dark" in theme_choice else "light"
        if new_theme != st.session_state.theme:
            st.session_state.theme = new_theme
            st.rerun()

        st.divider()

        # ── Region ────────────────────────────────────────────
        st.markdown("### 🗺️ Region Focus")
        regions = [
            "Bangalore", "Delhi", "Mumbai", "Jaipur",
            "Goa", "Kerala", "Varanasi",
            "Andhra Pradesh", "Tamil Nadu",   # ✅ ADDED
            "Custom / Upload",
        ]
        current_idx = (
            regions.index(st.session_state.selected_region)
            if st.session_state.selected_region in regions else 0
        )
        selected = st.selectbox(
            "region_select",
            options=regions,
            index=current_idx,
            label_visibility="collapsed",
        )
        if selected != st.session_state.selected_region:
            st.session_state.selected_region = selected
            st.rerun()

        if selected != "Custom / Upload":
            st.info(f"📍 Focused on **{selected}**", icon="ℹ️")

        st.divider()

        # ── File Upload ───────────────────────────────────────
        st.markdown("### 📂 Upload Local Guides")
        st.caption("Supported formats: PDF, TXT")

        uploaded_files = st.file_uploader(
            "upload_files",
            type=["pdf", "txt"],
            accept_multiple_files=True,
            label_visibility="collapsed",
        )

        if uploaded_files:
            new_files = [
                f for f in uploaded_files
                if f.name not in st.session_state.uploaded_files
            ]
            if new_files:
                for uf in new_files:
                    with st.spinner(f"⚙️ Processing {uf.name}..."):
                        try:
                            n = pipeline.add_uploaded_file(uf)
                            st.session_state.num_chunks += n
                            st.session_state.uploaded_files.add(uf.name)
                            st.success(f"✅ {uf.name} — {n} chunks indexed")
                        except Exception as e:
                            st.error(f"❌ {uf.name}: {e}")

        st.divider()

        # ── Session Controls ──────────────────────────────────
        st.markdown("### 🗑️ Session")
        if st.button("🗑️ Clear Chat History", use_container_width=True, key="clear_btn"):
            st.session_state.chat_history = []
            st.rerun()

        if st.button("♻️ Reset Vector Store", use_container_width=True, key="reset_vs_btn"):
            import shutil
            shutil.rmtree("./chroma_db", ignore_errors=True)
            st.session_state.num_chunks = 0
            st.session_state.pipeline_initialized = False
            st.session_state.uploaded_files = set()
            st.cache_resource.clear()
            st.success("Vector store reset. Restart the app.")
            st.rerun()

        render_sidebar_info(st.session_state.num_chunks)


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
def main():
    st.markdown(get_theme_css(st.session_state.theme), unsafe_allow_html=True)

    pipeline = ensure_pipeline_ready()

    render_sidebar(pipeline)

    render_header()

    if st.session_state.pending_query:
        query = st.session_state.pending_query
        st.session_state.pending_query = None
        handle_query(query, pipeline)

    st.markdown("#### 🚀 Quick Actions")
    quick_queries = {
        "💎 Hidden Gems":     "What are the hidden gems and lesser-known spots I should visit?",
        "🍜 Local Food":      "What local food and street dishes must I try? Where are the best spots?",
        "🙏 Cultural Tips":   "What cultural etiquette and customs should I know as a visitor?",
        "🚌 Transit Guide":   "How do I get around using local transport? Tips for auto, bus, metro?",
        "🌅 Morning Tips":    "What are the best things to do in the morning here?",
        "🌃 Evening & Night": "What are the best evening and nighttime experiences?",
    }

    cols = st.columns(len(quick_queries))
    for col, (label, query_text) in zip(cols, quick_queries.items()):
        with col:
            if st.button(label, use_container_width=True, key=f"qbtn_{label}"):
                region = st.session_state.selected_region
                if region and region != "Custom / Upload":
                    full_q = f"{query_text} (focusing on {region})"
                else:
                    full_q = query_text
                st.session_state.pending_query = full_q
                st.rerun()

    st.divider()

    if not st.session_state.chat_history:
        render_welcome_message()
    else:
        for message in st.session_state.chat_history:
            render_chat_message(
                role=message["role"],
                content=message["content"],
                sources=message.get("sources", []),
            )

    region = st.session_state.selected_region
    placeholder = (
        f"Ask about {region}... hidden gems, food, etiquette, transit..."
        if region and region != "Custom / Upload"
        else "Ask anything about local tourism, culture, or travel..."
    )
    user_input = st.chat_input(placeholder=placeholder, key="main_chat_input")
    if user_input:
        handle_query(user_input, pipeline)
        st.rerun()

if __name__ == "__main__":
    main()