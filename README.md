# Nexus RAG: Grounded Document Q&A Bot

Nexus RAG is a professional, local, persistent Retrieval-Augmented Generation (RAG) system. It enables users to ask natural language questions against a collection of custom files (PDF, DOCX, TXT) and receive highly accurate, grounded answers, complete with inline citations and similarity metrics. The project offers both a command-line interface (CLI) and an interactive, glassmorphism-themed Streamlit dashboard.

---

## 🛠️ Tech Stack & Dependencies

The project is built entirely in Python using modern, stable vector databases and Generative AI SDKs:

*   **Runtime:** Python 3.11+
*   **Vector Database:** `chromadb==0.4.22` (Local persistent vector database utilizing cosine distance similarity)
*   **Embedding Model:** `models/text-embedding-004` (via `google-generativeai>=0.3.0` API)
*   **Text Generator Model:** `gemini-2.5-flash-preview-09-2025` / `gemini-2.5-flash` (via `google-generativeai`)
*   **Document Parsers:**
    *   `pypdf==4.0.0` (Fast text extraction from PDF pages)
    *   `python-docx==1.1.0` (Structure-based paragraph and heading extraction from Word files)
*   **Web Framework:** `streamlit==1.30.0` (Interactive web-based UI dashboard)
*   **Utilities:**
    *   `python-dotenv==1.0.1` (Environment variables loader)
    *   `tqdm==4.66.0` (Console ingestion progress visualization)
    *   `reportlab==4.0.0` (Mock data generation for testing)

---

## 🏗️ Architecture Overview

The pipeline implements standard separation of concerns: **Ingestion** (creating the vector index) and **Querying** (retrieval and generation).

```mermaid
flowchart TD
    %% Ingestion Flow
    subgraph Ingestion Pipeline (ingest.py)
        A[Local Documents: PDF, DOCX, TXT] --> B[Text Extractor]
        B --> C[Page & Heading Metadata Mapping]
        C --> D[Recursive Character Text Splitter]
        D --> E[Batch Embedding Generator: text-embedding-004]
        E --> F[(ChromaDB Vector Store: ./db)]
    end

    %% Querying Flow
    subgraph Query Pipeline (query.py)
        G[User Query] --> H[Query Embedder]
        H --> I[Similarity Search]
        F --> I
        I -->|Top-K Context Chunks| J[Grounded Prompt Compiler]
        G --> J
        J --> K[Gemini 2.5 LLM Generator]
        K --> L[Synthesized Response with Citations]
    end
    
    style Ingestion Pipeline fill:#1e1e2e,stroke:#7c3aed,stroke-width:2px,color:#fff
    style Query Pipeline fill:#181825,stroke:#3b82f6,stroke-width:2px,color:#fff
    style F fill:#313244,stroke:#f5e0dc,stroke-width:2px,color:#fff
```

---

## 🧠 Algorithmic Design Decisions

### 1. Chunking Strategy: Recursive Character Splitting
Rather than using a fixed-size character slice that routinely breaks sentences and mid-word boundaries, we built a custom **Recursive Character Splitter**.
*   **How it works:** It attempts to partition text using a list of delimiters ordered from largest semantic boundaries to smallest: `["\n\n", "\n", " ", ""]`.
*   **Why it was chosen:** This prioritizes keeping paragraphs and sentences intact, ensuring that chunks retain cohesive semantic meaning.
*   **Hyperparameters:** We default to a chunk size of **800 characters** with an overlap of **150 characters**. The 150-character overlap prevents critical facts on split boundaries from losing their surrounding context.

### 2. Embedding Model: Google Gemini `text-embedding-004`
We use `text-embedding-004` which maps text to dense **768-dimensional vectors**. It offers state-of-the-art capability in capturing semantic intent in English and multi-lingual documents, comparing favorably against local models like SBERT while keeping the local codebase lightweight.

### 3. Vector Database: ChromaDB
We selected **ChromaDB** as the vector database because:
*   It operates fully locally (in-process) without needing a Docker container or server.
*   It easily persists database files directly to a folder (`./db`), allowing instant startup of query scripts without re-indexing.
*   It natively supports custom embedding function integrations, making batch updates simple.
*   We use **Cosine Distance** (`hnsw:space: cosine`) as the distance metric, which is the standard for normalizing document lengths in text matching.

---

## 🚀 Setup & Execution Guide

### Prerequisites
Ensure Python 3.11+ is installed.

### 1. Clone & Set Up Directory
Create a project folder and copy the source code:
```bash
mkdir document-qa-bot
cd document-qa-bot
```

### 2. Set Up Virtual Environment & Dependencies
Initialize a Python virtual environment and install packages:
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# macOS/Linux
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a file named `.env` in the root of the project:
```env
GEMINI_API_KEY=your_google_gemini_api_key_here
```
*(Make sure not to commit this file to public version control).*

### 4. Generate Sample Documents (To Run Out-of-the-Box)
We have included a programmatic data generator to compile 5 multi-domain documents (business report, scientific paper, AI hardware factsheet, security policy, space FAQ) containing at least 500 words each.
```bash
python generate_samples.py
```
This generates:
*   `data/business_report.pdf` (2-page financial summary)
*   `data/scientific_paper.pdf` (2-page paper on Shor's and Grover's algorithms)
*   `data/factsheet.docx` (Hardware specifications for AI acceleration hardware)
*   `data/security_policies.txt` (Password and Remote Work corporate security rules)
*   `data/space_exploration_faq.txt` (Artemis Lunar Base operations overview)

### 5. Index the Documents
Run the ingestion pipeline to parse documents, chunk, generate embeddings, and save the ChromaDB database to the local `./db/` directory:
```bash
python src/ingest.py
```

### 6. Run the Chatbot

#### Option A: Command Line Interface (Interactive Loop)
Start the CLI to query documents directly from your terminal:
```bash
python src/cli.py
```
*Useful commands inside the CLI:*
*   `/ingest` - re-run document scanning and vector index generation.
*   `/exit` or `/quit` - exit the program.

#### Option B: Streamlit Web Dashboard (Recommended)
Launch the responsive web dashboard for a visual, user-friendly UI:
```bash
streamlit run src/main.py
```
Open the local URL (usually `http://localhost:8501`) in your browser to experience the chatbot, upload new documents, tune parameters, and inspect similarity scores.

---

## ❓ Example Queries & Expected Grounding Themes

Test the bot using these sample questions:

1.  **Question:** *What are the financial metrics of Acme Corporation for FY2025?*
    *   **Theme:** Retrieved from `business_report.pdf` (Revenue: $425.8M, operating income: $78.4M, net profit: 15.3%, free cash flow: $62.1M).
2.  **Question:** *What is the difference between Shor's and Grover's algorithm in terms of speedup?*
    *   **Theme:** Retrieved from `scientific_paper.pdf` (Shor's factors primes in polynomial time $O((\log N)^3)$ vs. Grover's unstructured search providing a quadratic speedup $O(\sqrt{N})$).
3.  **Question:** *What are the hardware specifications of the OmniCore AI Accelerator Box v4.2?*
    *   **Theme:** Retrieved from `factsheet.docx` (16 OmniTensor Gen4 cores, 120 TOPS INT8, 32GB LPDDR5 ECC RAM, 512GB NVMe SSD).
4.  **Question:** *What are the password requirements for Acme Corporation?*
    *   **Theme:** Retrieved from `security_policies.txt` (Min 14 characters, uppercase, lowercase, numbers, special characters, change every 90 days, mandatory MFA).
5.  **Question:** *Why is the Artemis Base Camp located at the lunar South Pole?*
    *   **Theme:** Retrieved from `space_exploration_faq.txt` (Peaks of eternal light for solar power, permanently shadowed craters for water ice harvesting).
6.  **Unanswerable Question:** *Who won the world cup in 2022?*
    *   **Theme:** Grounding enforcement will output: *"I am sorry, but the provided documents do not contain the answer to your question."*

---

## ⚠️ Known Limitations

1.  **Tabular Data & Charts in PDFs:** Raw text extraction using `pypdf` strips visual coordinate styling, which can make complex multi-column financial tables or charts difficult to parse semantically.
2.  **Context Window Dilution:** While setting a high Top-K (e.g. k=10) retrieves more reference blocks, it also introduces noise and increases API token usage, occasionally diluting the relevance of the LLM's final answer.
3.  **Lack of Image OCR:** Embedded images or diagrams in PDF/DOCX files are skipped during text extraction.
