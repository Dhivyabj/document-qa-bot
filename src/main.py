import os
import sys
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

# Add parent directory to sys.path to allow imports
sys.path.append(str(Path(__file__).resolve().parent.parent))

import chromadb
from src.embedding import GeminiEmbeddingFunction

# Load local environment variables
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from src.ingest import run_ingest_pipeline
from src.query import query_rag_pipeline
from src.config import (
    DATA_DIR,
    DB_DIR,
    DEFAULT_CHUNK_SIZE,
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_K,
    DEFAULT_GENERATIVE_MODEL,
    get_api_key
)

# Set page configurations
st.set_page_config(
    page_title="Nexus RAG - Document Q&A Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling (Dark mode/Glassmorphism feel)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Space+Grotesk:wght@400;600&display=swap');
    
    /* App-wide styling */
    .stApp {
        background-color: #0f111a;
        color: #e2e8f0;
        font-family: 'Outfit', sans-serif;
    }
    
    /* Headers styling */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 600 !important;
        color: #ffffff !important;
    }
    
    /* Title gradient */
    .gradient-text {
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3rem;
        margin-bottom: 0.5rem;
    }
    
    .subtitle-text {
        font-size: 1.15rem;
        color: #94a3b8;
        margin-bottom: 2rem;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #161925 !important;
        border-right: 1px solid #2d3142;
    }
    
    /* Glassmorphism containers */
    .glass-card {
        background: rgba(30, 41, 59, 0.45);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
        border-color: rgba(99, 102, 241, 0.3);
    }
    
    /* Citation badges */
    .citation-badge {
        display: inline-block;
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(168, 85, 247, 0.2) 100%);
        border: 1px solid rgba(168, 85, 247, 0.4);
        color: #e2e8f0;
        padding: 4px 10px;
        border-radius: 100px;
        font-size: 0.8rem;
        margin: 4px;
        font-weight: 600;
    }
    
    /* Source block style */
    .source-block {
        background-color: #1e1b4b;
        border-left: 4px solid #8b5cf6;
        padding: 12px;
        margin: 8px 0;
        border-radius: 0 8px 8px 0;
        font-size: 0.9rem;
    }
    
    /* Buttons styling */
    .stButton>button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4) !important;
    }
    
    .stButton>button:hover {
        transform: scale(1.02) !important;
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.6) !important;
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
    }
    
    /* Horizontal lines styling */
    hr {
        border-color: rgba(255, 255, 255, 0.08) !important;
    }
    
    /* Chat message bubble styling overrides */
    [data-testid="chatAvatarIcon-user"] {
        background-color: #6366f1 !important;
    }
    
    [data-testid="chatAvatarIcon-assistant"] {
        background-color: #8b5cf6 !important;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to check database state
def get_db_stats():
    if not DB_DIR.exists():
        return 0, []
    try:
        # We need a client with our embedding function to inspect documents
        api_key = st.session_state.get("api_key", get_api_key())
        if not api_key:
            return 0, []
        client = chromadb.PersistentClient(path=str(DB_DIR))
        embedding_fn = GeminiEmbeddingFunction(
            api_key=api_key,
            model_name="models/text-embedding-004"
        )
        collection = client.get_collection("document_knowledge_base", embedding_function=embedding_fn)
        results = collection.get()
        if results and results["documents"]:
            sources = list(set([m.get("source") for m in results["metadatas"] if m]))
            return len(results["documents"]), sources
    except Exception:
        pass
    return 0, []

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar panel
with st.sidebar:
    st.markdown("### ⚙️ System Control Center")
    st.markdown("---")
    
    # API Key Management
    env_key = get_api_key()
    has_env_key = env_key and env_key != "YOUR_GEMINI_API_KEY_HERE"
    
    if has_env_key:
        st.markdown("""
        <div style='background-color: rgba(16, 185, 129, 0.1); border: 1px solid #10b981; padding: 12px; border-radius: 8px; margin-bottom: 15px;'>
            <span style='color: #10b981; font-weight: 600; font-size: 0.95rem;'>🟢 API Status: Connected</span>
            <div style='font-size: 0.75rem; color: #94a3b8; margin-top: 4px;'>Using key loaded from environment (.env)</div>
        </div>
        """, unsafe_allow_html=True)
        st.session_state["api_key"] = env_key
        os.environ["GEMINI_API_KEY"] = env_key
        api_key_input = env_key
    else:
        api_key_input = st.text_input(
            "🔑 Google Gemini API Key",
            value="",
            type="password",
            help="Provide your Google Gemini API Key. If set in .env, it loads automatically."
        )
        if api_key_input:
            st.session_state["api_key"] = api_key_input
            os.environ["GEMINI_API_KEY"] = api_key_input
    
    # RAG Tuning Parameters
    st.markdown("#### 🔧 Hyperparameter Configuration")
    chunk_size = st.slider("Chunk Size (characters)", min_value=200, max_value=2000, value=DEFAULT_CHUNK_SIZE, step=50)
    chunk_overlap = st.slider("Chunk Overlap (characters)", min_value=50, max_value=500, value=DEFAULT_CHUNK_OVERLAP, step=25)
    top_k = st.slider("Retrieve Top-K Chunks", min_value=1, max_value=10, value=DEFAULT_K)
    
    model_choice = st.selectbox(
        "Generative LLM Model",
        options=["gemini-2.5-flash-preview-09-2025", "gemini-2.5-flash", "gemini-2.5-pro"],
        index=0
    )
    
    st.markdown("---")
    
    # Ingestion Trigger
    st.markdown("#### ⚡ Database Operations")
    if st.button("🔄 Trigger Full Ingestion"):
        if not api_key_input:
            st.error("Please enter a valid API Key first!")
        else:
            with st.spinner("Processing documents, extracting text, generating embeddings, and indexing database..."):
                try:
                    run_ingest_pipeline(DATA_DIR, DB_DIR, chunk_size, chunk_overlap)
                    st.success("Database successfully indexed!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Ingestion failed: {e}")

# Main Layout
st.markdown('<div class="gradient-text">Nexus RAG</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-text">A professional, persistent Document Q&A Bot powered by ChromaDB & Google Gemini</div>', unsafe_allow_html=True)

# Verification / Alert banners
current_key = st.session_state.get("api_key", get_api_key())
if not current_key or current_key == "YOUR_GEMINI_API_KEY_HERE":
    st.warning("⚠️ No API Key detected. Please configure your API key in the sidebar or in your .env file to enable the chatbot.")

# Check database stats
num_chunks, indexed_docs = get_db_stats()

# Grid: Document Management & DB Stats
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 📥 Document Upload Hub")
    uploaded_files = st.file_uploader(
        "Upload new documents dynamically (PDF, DOCX, TXT supported)",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        files_saved = 0
        for uploaded_file in uploaded_files:
            file_path = DATA_DIR / uploaded_file.name
            # Check if file exists to prevent writing identical files
            if not file_path.exists():
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                files_saved += 1
                
        if files_saved > 0:
            st.success(f"Successfully saved {files_saved} new document(s) to 'data/' folder!")
            if st.button("⚡ Re-index Vector Database"):
                with st.spinner("Re-indexing..."):
                    run_ingest_pipeline(DATA_DIR, DB_DIR, chunk_size, chunk_overlap)
                    st.success("Re-indexing complete!")
                    st.rerun()

with col2:
    st.markdown("### 📊 Vector Database Status")
    with st.container():
        st.markdown(f"""
        <div class="glass-card">
            <h4>Index Statistics</h4>
            <hr/>
            <p><b>Total Chunks:</b> {num_chunks}</p>
            <p><b>Distinct Documents:</b> {len(indexed_docs)}</p>
        </div>
        """, unsafe_allow_html=True)

# Document Manager Tab / Accordion
with st.expander("📂 View Current Document Collection & Indexed Files", expanded=False):
    files_in_folder = list(DATA_DIR.glob("*")) if DATA_DIR.exists() else []
    if files_in_folder:
        st.write("The following files are present in your `/data` folder:")
        file_list = []
        for i, f in enumerate(files_in_folder):
            size_kb = f.stat().st_size / 1024
            is_indexed = "Yes" if f.name in indexed_docs else "No"
            file_list.append({
                "Index": i+1,
                "Filename": f.name,
                "Filetype": f.suffix.upper(),
                "Size (KB)": f"{size_kb:.2f}",
                "Indexed in DB": is_indexed
            })
        st.table(file_list)
    else:
        st.info("The document directory is empty. Run generate_samples.py or upload files above to populate.")

st.markdown("---")
st.markdown("### 💬 Grounded Chat Interface")

# Display conversation messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        # If there are sources, show them in an expander
        if msg["role"] == "assistant" and msg.get("sources"):
            with st.expander("🔍 View Retrieved Grounding Context & Similarity Metrics"):
                for s in msg["sources"]:
                    st.markdown(f"""
                    <div class="source-block">
                        <b>{s['source']}</b> (Page/Section: {s['page']}) &nbsp;&bull;&nbsp; <i>Cosine Distance: {s['distance']:.4f}</i><br/>
                        <p style='margin-top: 6px; font-style: italic;'>"{s['text']}"</p>
                    </div>
                    """, unsafe_allow_html=True)

# Input container
if user_query := st.chat_input("Ask a question about your documents (e.g. 'What are the main objectives of the Artemis program?')"):
    # Append user message
    st.session_state.messages.append({"role": "user", "content": user_query})
    
    with st.chat_message("user"):
        st.write(user_query)
        
    with st.chat_message("assistant"):
        with st.spinner("Retrieving facts and generating grounded answer..."):
            result = query_rag_pipeline(
                user_query=user_query,
                db_path=DB_DIR,
                k=top_k,
                model_name=model_choice
            )
            
            answer = result["answer"]
            sources = result.get("raw_context", [])
            
            st.write(answer)
            
            # Print citations inside an expander
            if sources:
                with st.expander("🔍 View Retrieved Grounding Context & Similarity Metrics"):
                    for s in sources:
                        st.markdown(f"""
                        <div class="source-block">
                            <b>{s['source']}</b> (Page/Section: {s['page']}) &nbsp;&bull;&nbsp; <i>Cosine Distance: {s['distance']:.4f}</i><br/>
                            <p style='margin-top: 6px; font-style: italic;'>"{s['text']}"</p>
                        </div>
                        """, unsafe_allow_html=True)
            
            # Save assistant message
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })
