import os
import sys
from pathlib import Path


def load_dotenv(dotenv_path):
    """Load environment variables from a .env file if present."""
    dotenv_path = Path(dotenv_path)
    if not dotenv_path.is_file():
        return False

    with dotenv_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"\'')
            if key and key not in os.environ:
                os.environ[key] = value
    return True

# Add parent directory to sys.path to allow imports
sys.path.append(str(Path(__file__).resolve().parent.parent))

# Load local environment variables (.env)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from src.ingest import run_ingest_pipeline
from src.query import query_rag_pipeline
from src.config import DATA_DIR, DB_DIR, get_api_key

def check_setup():
    """Checks if API key and database are set up."""
    api_key = get_api_key()
    if not api_key:
        print("\n[WARNING] GEMINI_API_KEY is not set.")
        print("Please create a '.env' file in the project root with your key:")
        print("GEMINI_API_KEY=your_actual_api_key_here\n")
        return False
    return True

def print_help():
    print("\nAvailable Commands:")
    print("  /ingest  - Run the document ingestion pipeline (re-index data/)")
    print("  /help    - Show this help message")
    print("  /exit    - Exit the program")
    print("  /quit    - Exit the program\n")

def main():
    print("=" * 60)
    print("       Document Q&A Bot with RAG (Command Line Interface)")
    print("=" * 60)
    
    if not check_setup():
        print("Continuing, but query generation will fail without an API Key.")
        
    # Check if DB exists, if not, ask to ingest
    db_exists = DB_DIR.exists() and any(DB_DIR.iterdir())
    if not db_exists:
        print("\n[Notice] Vector database not found or empty.")
        choice = input("Would you like to run the ingestion pipeline now on the 'data/' folder? (y/n): ")
        if choice.lower() == 'y':
            run_ingest_pipeline(DATA_DIR, DB_DIR)
        else:
            print("Skipping ingestion. Note that queries will return errors until data is indexed.")
            
    print("\nReady for your questions. Type your query and press Enter.")
    print_help()
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            if not user_input:
                continue
                
            if user_input.lower() in ["/exit", "/quit"]:
                print("Goodbye!")
                break
                
            if user_input.lower() == "/help":
                print_help()
                continue
                
            if user_input.lower() == "/ingest":
                print("\nStarting ingestion pipeline...")
                run_ingest_pipeline(DATA_DIR, DB_DIR)
                continue
                
            print("Thinking...")
            result = query_rag_pipeline(user_input, DB_DIR)
            
            print("\nBot:")
            print(result["answer"])
            
            # Print citations
            if result.get("raw_context"):
                print("\n" + "-"*40)
                print("Retrieved Source Chunks:")
                for i, ctx in enumerate(result["raw_context"]):
                    print(f"  [{i+1}] {ctx['source']} (Page/Section: {ctx['page']}) [Similarity Distance: {ctx['distance']:.4f}]")
                    # Optionally print snippet
                    snippet = ctx['text'][:150].replace('\n', ' ')
                    print(f"      Snippet: \"{snippet}...\"")
                print("-"*40)
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    main()
