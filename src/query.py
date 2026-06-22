import os
import sys
from pathlib import Path
import google.generativeai as genai
import chromadb

# Add parent directory to sys.path to allow imports
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.embedding import GeminiEmbeddingFunction

from src.config import (
    DB_DIR,
    EMBEDDING_MODEL,
    DEFAULT_GENERATIVE_MODEL,
    DEFAULT_K,
    get_api_key
)

def query_rag_pipeline(user_query: str, db_path: Path = DB_DIR, k: int = DEFAULT_K, model_name: str = DEFAULT_GENERATIVE_MODEL) -> dict:
    """
    Retrieves the top-k relevant chunks from ChromaDB, builds a grounded prompt, 
    and queries the Google Gemini model to generate a cited response.
    """
    api_key = get_api_key()
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        return {
            "answer": "Error: GEMINI_API_KEY is not configured. Please open the '.env' file at the project root and replace 'YOUR_GEMINI_API_KEY_HERE' with your actual Google Gemini API key.",
            "citations": [],
            "raw_context": []
        }

    # Connect to persistent ChromaDB
    if not db_path.exists():
        return {
            "answer": "Error: The vector database does not exist. Please run ingestion first to index documents.",
            "citations": [],
            "raw_context": []
        }
        
    client = chromadb.PersistentClient(path=str(db_path))
    
    # Initialize the Gemini embedding function
    embedding_fn = GeminiEmbeddingFunction(
        api_key=api_key,
        model_name=EMBEDDING_MODEL
    )
    
    try:
        collection = client.get_collection(
            name="document_knowledge_base",
            embedding_function=embedding_fn
        )
    except Exception as e:
        return {
            "answer": f"Error: Could not retrieve the document collection from DB. Have you run ingestion? Details: {e}",
            "citations": [],
            "raw_context": []
        }

    # Query the collection for top k closest results
    # ChromaDB automatically handles embedding generation for the query_texts via embedding_fn
    results = collection.query(
        query_texts=[user_query],
        n_results=k
    )
    
    # Check if we got any results
    if not results or not results['documents'] or not results['documents'][0]:
        return {
            "answer": "I am sorry, but the provided documents do not contain the answer to your question.",
            "citations": [],
            "raw_context": []
        }

    # Format the retrieved documents as background context blocks
    context_blocks = []
    citations = []
    raw_contexts = []
    
    for doc, meta, dist in zip(results['documents'][0], results['metadatas'][0], results['distances'][0]):
        source_name = meta.get('source', 'Unknown')
        page_num = meta.get('page', 'Unknown')
        citation_str = f"Source: {source_name}, Page/Section: {page_num}"
        
        # Store detailed context for display
        raw_contexts.append({
            "text": doc,
            "source": source_name,
            "page": page_num,
            "distance": dist
        })
        
        context_blocks.append(f"[{citation_str}]\nContext: {doc}")
        citations.append(citation_str)

    context_payload = "\n\n---\n\n".join(context_blocks)

    # Set up grounding system prompt
    system_prompt = (
        "You are a professional, accurate document Q&A assistant.\n"
        "Your task is to answer the user's question using ONLY the provided document context below.\n"
        "For every fact you state, you MUST cite the source (filename and page or section) inline next to the fact. "
        "For example, '(Source: business_report.pdf, Page/Section: 1)' or '(Source: factsheet.docx, Page/Section: 1. Product Overview)'.\n"
        "If the answer cannot be found in the context, clearly state: "
        "'I am sorry, but the provided documents do not contain the answer to your question.'\n"
        "Do not make up facts, do not use external knowledge sources, and do not extrapolate beyond the provided information."
    )

    prompt = (
        f"{system_prompt}\n\n"
        f"CONTEXT INFORMATION:\n"
        f"{context_payload}\n\n"
        f"USER QUESTION: {user_query}\n\n"
        f"GROUNDED ANSWER:"
    )

    # Configure the Gemini API
    genai.configure(api_key=api_key)
    
    try:
        # Use generative model to synthesize answer
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        answer = response.text
    except Exception as e:
        # Fallback to the main production model if preview model is unavailable
        try:
            fallback_model = "gemini-2.5-flash"
            model = genai.GenerativeModel(fallback_model)
            response = model.generate_content(prompt)
            answer = response.text
        except Exception as e_fallback:
            return {
                "answer": f"Error calling Google Gemini API: {e_fallback}",
                "citations": citations,
                "raw_context": raw_contexts
            }

    return {
        "answer": answer,
        "citations": list(set(citations)), # Deduplicated list
        "raw_context": raw_contexts
    }
