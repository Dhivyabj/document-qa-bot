import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to sys.path to allow imports
sys.path.append(str(Path(__file__).resolve().parent))

# Load env file
load_dotenv(Path(__file__).resolve() / ".env")

from src.config import DATA_DIR, DB_DIR, get_api_key
from src.ingest import extract_document_text, chunk_extracted_pages
from src.query import query_rag_pipeline

def test_pipeline():
    print("--- Running Basic Verification Checks ---")
    
    # 1. API Key check
    key = get_api_key()
    if not key:
        print("[FAIL] GEMINI_API_KEY is not configured in .env or environment.")
        return
    print(f"[SUCCESS] API Key detected: {key[:5]}...{key[-5:] if len(key) > 10 else ''}")

    # 2. Check source documents
    files = list(DATA_DIR.glob("*"))
    if not files:
        print(f"[FAIL] No source documents found in '{DATA_DIR}'. Run generate_samples.py first.")
        return
    print(f"[SUCCESS] Found {len(files)} source documents in data folder.")
    
    # 3. Test Ingest parser on first document
    first_file = files[0]
    print(f"Testing text extraction from: {first_file.name}...")
    pages = extract_document_text(first_file)
    if not pages:
        print(f"[FAIL] Could not extract text from {first_file.name}")
        return
    print(f"[SUCCESS] Extracted {len(pages)} sections/pages from {first_file.name}")
    
    # 4. Test chunking
    chunks = chunk_extracted_pages(pages, chunk_size=400, chunk_overlap=50)
    if not chunks:
        print("[FAIL] Chunking resulted in zero segments.")
        return
    print(f"[SUCCESS] Created {len(chunks)} overlapping chunks.")
    print(f"Sample Chunk 1 Metadata: {chunks[0]['metadata']}")
    print(f"Sample Chunk 1 Snippet: \"{chunks[0]['text'][:100]}...\"")
    
    # 5. Check database files
    db_files = list(DB_DIR.glob("*"))
    if not db_files:
        print("[WARNING] Vector database folder is empty. Please run: python src/ingest.py")
    else:
        print(f"[SUCCESS] Local ChromaDB exists with {len(db_files)} files in db/ folder.")
        
        # Test basic query
        print("\nTesting Query Retrieval and Synthesizer...")
        query_text = "What is Shor's algorithm?"
        print(f"Asking: '{query_text}'")
        result = query_rag_pipeline(query_text, DB_DIR, k=2)
        print("\nResponse:")
        print(result["answer"])
        print("\nCitations Used:")
        for cit in result["citations"]:
            print(f" - {cit}")
            
    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    test_pipeline()
