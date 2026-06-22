import os
import sys
from pathlib import Path
from pypdf import PdfReader
import docx
import chromadb
from tqdm import tqdm

# Add parent directory to sys.path to allow imports when running as script
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.embedding import GeminiEmbeddingFunction

from src.config import (
    DATA_DIR,
    DB_DIR,
    EMBEDDING_MODEL,
    DEFAULT_CHUNK_SIZE,
    DEFAULT_CHUNK_OVERLAP,
    get_api_key
)

def extract_pdf_pages(file_path: Path) -> list[dict]:
    """
    Extracts text page-by-page from a PDF, tracking page numbers and file source.
    """
    extracted_data = []
    file_name = file_path.name
    try:
        reader = PdfReader(str(file_path))
        for index, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and text.strip():
                # Clean up multiple whitespaces
                clean_text = " ".join(text.split())
                extracted_data.append({
                    "text": clean_text,
                    "metadata": {
                        "source": file_name,
                        "page": index + 1  # 1-indexed
                    }
                })
    except Exception as e:
        print(f"Error reading PDF {file_name}: {e}")
    return extracted_data

def extract_docx_sections(file_path: Path) -> list[dict]:
    """
    Extracts text from DOCX, partitioning by headings or sections to maintain semantic structure.
    If no headings are found, it partitions by paragraph blocks.
    """
    extracted_data = []
    file_name = file_path.name
    try:
        doc = docx.Document(str(file_path))
        current_section = "General Overview"
        section_text_blocks = []
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
                
            # If the paragraph is a heading, we start a new section
            if para.style.name.startswith("Heading"):
                # Save previous section if it has content
                if section_text_blocks:
                    clean_text = " ".join(" ".join(section_text_blocks).split())
                    extracted_data.append({
                        "text": clean_text,
                        "metadata": {
                            "source": file_name,
                            "page": current_section  # Store section name as page metadata
                        }
                    })
                    section_text_blocks = []
                current_section = text
            else:
                section_text_blocks.append(text)
                
        # Append the final section
        if section_text_blocks:
            clean_text = " ".join(" ".join(section_text_blocks).split())
            extracted_data.append({
                "text": clean_text,
                "metadata": {
                    "source": file_name,
                    "page": current_section
                }
            })
    except Exception as e:
        print(f"Error reading DOCX {file_name}: {e}")
    return extracted_data

def extract_txt_sections(file_path: Path) -> list[dict]:
    """
    Extracts text from TXT files, splitting by main section markers (e.g. '1. ', 'Q1:') 
    or major double newlines to mimic document pages.
    """
    extracted_data = []
    file_name = file_path.name
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        # Let's split by double newline to identify paragraph groups/sections
        sections = content.split("\n\n")
        current_section_name = "Header"
        section_text_blocks = []
        
        for sec in sections:
            sec_clean = sec.strip()
            if not sec_clean:
                continue
            
            # Check if this paragraph looks like a section header (short line or starts with number/Q)
            lines = sec_clean.split("\n")
            first_line = lines[0].strip()
            
            is_new_header = (
                (first_line.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9."))) or
                (first_line.startswith(("Q1:", "Q2:", "Q3:", "Q4:", "Q5:", "Q6:", "Q7:", "Q8:", "Q9:", "FAQ:"))) or
                (len(first_line) < 60 and first_line.isupper()) or
                (first_line.endswith("---"))
            )
            
            if is_new_header and len(lines) == 1:
                # If it's a standalone header, start new section
                if section_text_blocks:
                    clean_text = " ".join(" ".join(section_text_blocks).split())
                    extracted_data.append({
                        "text": clean_text,
                        "metadata": {
                            "source": file_name,
                            "page": current_section_name
                        }
                    })
                    section_text_blocks = []
                current_section_name = first_line
            elif is_new_header:
                # If header is followed by text in the same block
                if section_text_blocks:
                    clean_text = " ".join(" ".join(section_text_blocks).split())
                    extracted_data.append({
                        "text": clean_text,
                        "metadata": {
                            "source": file_name,
                            "page": current_section_name
                        }
                    })
                current_section_name = first_line
                section_text_blocks = [" ".join(lines[1:])]
            else:
                section_text_blocks.append(sec_clean)
                
        # Append the final section
        if section_text_blocks:
            clean_text = " ".join(" ".join(section_text_blocks).split())
            extracted_data.append({
                "text": clean_text,
                "metadata": {
                    "source": file_name,
                    "page": current_section_name
                }
            })
            
    except Exception as e:
        print(f"Error reading TXT {file_name}: {e}")
    return extracted_data

def extract_document_text(file_path: Path) -> list[dict]:
    """
    Dispatches file to the correct extraction handler based on extension.
    """
    ext = file_path.suffix.lower()
    if ext == ".pdf":
        return extract_pdf_pages(file_path)
    elif ext == ".docx":
        return extract_docx_sections(file_path)
    elif ext in [".txt", ".md"]:
        return extract_txt_sections(file_path)
    else:
        print(f"Unsupported file type: {ext} for {file_path.name}")
        return []

def recursive_split_text(text: str, separators: list[str], chunk_size: int, chunk_overlap: int) -> list[str]:
    """
    Recursively splits a text into chunks of maximum size, keeping boundary context through overlaps.
    """
    if len(text) <= chunk_size or not separators:
        return [text]
    
    separator = separators[0]
    next_separators = separators[1:]
    
    # Split text by current separator
    if separator == "":
        splits = list(text)
    else:
        splits = text.split(separator)
        
    chunks = []
    current_chunk = []
    current_len = 0
    
    for part in splits:
        # Add the separator back (except at the end or character-level split)
        part_with_sep = part + separator if separator != "" else part
        part_len = len(part_with_sep)
        
        if part_len > chunk_size:
            # If a single part exceeds chunk_size, split recursively with next separators
            if current_chunk:
                chunks.append(separator.join(current_chunk) if separator != "" else "".join(current_chunk))
                current_chunk = []
                current_len = 0
            
            sub_chunks = recursive_split_text(part, next_separators, chunk_size, chunk_overlap)
            chunks.extend(sub_chunks)
        elif current_len + part_len > chunk_size:
            # Current chunk is full. Save it.
            if current_chunk:
                chunks.append(separator.join(current_chunk) if separator != "" else "".join(current_chunk))
            
            # Start new chunk with overlap
            overlap_chunk = []
            overlap_len = 0
            for prev in reversed(current_chunk):
                prev_with_sep = prev + separator if separator != "" else prev
                if overlap_len + len(prev_with_sep) <= chunk_overlap:
                    overlap_chunk.insert(0, prev)
                    overlap_len += len(prev_with_sep)
                else:
                    break
            
            current_chunk = overlap_chunk + [part]
            current_len = overlap_len + part_len
        else:
            current_chunk.append(part)
            current_len += part_len
            
    if current_chunk:
        chunks.append(separator.join(current_chunk) if separator != "" else "".join(current_chunk))
        
    final_chunks = []
    for c in chunks:
        c_stripped = c.strip()
        if c_stripped:
            final_chunks.append(c_stripped)
    return final_chunks

def chunk_extracted_pages(pages: list[dict], chunk_size: int = DEFAULT_CHUNK_SIZE, chunk_overlap: int = DEFAULT_CHUNK_OVERLAP) -> list[dict]:
    """
    Takes extracted pages/sections, splits them into overlapping chunks, 
    and copies over document metadata.
    """
    chunks = []
    separators = ["\n\n", "\n", " ", ""]
    
    for page in pages:
        text = page["text"]
        metadata = page["metadata"]
        
        split_segments = recursive_split_text(text, separators, chunk_size, chunk_overlap)
        
        for idx, segment in enumerate(split_segments):
            chunks.append({
                "text": segment,
                "metadata": {
                    "source": metadata["source"],
                    "page": str(metadata["page"]),
                    "chunk_index": idx
                }
            })
            
    return chunks

def save_to_vector_db(chunks: list[dict], db_path: Path = DB_DIR, clear_existing: bool = True):
    """
    Embeds text chunks and saves them in a persistent disk-based ChromaDB.
    """
    api_key = get_api_key()
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        raise ValueError("GEMINI_API_KEY is not configured. Please open the '.env' file at the project root and replace 'YOUR_GEMINI_API_KEY_HERE' with your actual Google Gemini API key.")
        
    client = chromadb.PersistentClient(path=str(db_path))
    
    # Initialize the Google Gemini embedding function
    embedding_fn = GeminiEmbeddingFunction(
        api_key=api_key,
        model_name=EMBEDDING_MODEL
    )
    
    collection_name = "document_knowledge_base"
    
    if clear_existing:
        try:
            client.delete_collection(collection_name)
            print(f"Cleared existing collection '{collection_name}'.")
        except Exception:
            pass # Collection did not exist
            
    collection = client.get_or_create_collection(
        name=collection_name,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"}
    )
    
    # Prepare batch data
    ids = []
    documents = []
    metadatas = []
    
    for i, chunk in enumerate(chunks):
        ids.append(f"doc_{chunk['metadata']['source']}_chunk_{chunk['metadata']['chunk_index']}_{i}")
        documents.append(chunk["text"])
        metadatas.append(chunk["metadata"])
        
    # ChromaDB handles batch embedding calls automatically through our embedding function wrapper
    # We slice additions into reasonable batch sizes (e.g. 50 chunks per batch) to avoid network request limits
    batch_size = 50
    print(f"Indexing {len(chunks)} chunks into vector database...")
    for idx in tqdm(range(0, len(chunks), batch_size), desc="Ingesting Batches"):
        end_idx = min(idx + batch_size, len(chunks))
        collection.add(
            ids=ids[idx:end_idx],
            documents=documents[idx:end_idx],
            metadatas=metadatas[idx:end_idx]
        )
        
    print(f"Successfully indexed {len(chunks)} chunks in the vector database.")

def run_ingest_pipeline(data_dir: Path = DATA_DIR, db_path: Path = DB_DIR, chunk_size: int = DEFAULT_CHUNK_SIZE, chunk_overlap: int = DEFAULT_CHUNK_OVERLAP):
    """
    Full pipeline: reads files from data_dir, extracts text, chunks it, and indexes to ChromaDB.
    """
    print(f"Scanning directory: {data_dir}")
    if not data_dir.exists():
        print(f"Data directory '{data_dir}' does not exist.")
        return
        
    files = [f for f in data_dir.iterdir() if f.is_file()]
    if not files:
        print("No files found to index. Please generate or add documents first.")
        return
        
    all_pages = []
    for file_path in files:
        print(f"Extracting text from {file_path.name}...")
        pages = extract_document_text(file_path)
        all_pages.extend(pages)
        print(f"  Extracted {len(pages)} sections/pages.")
        
    if not all_pages:
        print("No text could be extracted from any document.")
        return
        
    print(f"Total extracted pages/sections: {len(all_pages)}")
    chunks = chunk_extracted_pages(all_pages, chunk_size, chunk_overlap)
    print(f"Total chunks created: {len(chunks)}")
    
    save_to_vector_db(chunks, db_path)

if __name__ == "__main__":
    run_ingest_pipeline()
