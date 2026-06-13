# AI Document Intelligence

AI Document Intelligence is a Python pipeline for processing insurance claim PDF documents and preparing them for retrieval augmented generation (RAG). It extracts text from claim PDFs, combines documents by claim ID, cleans the text, creates overlapping chunks, validates chunk quality, stores embeddings in ChromaDB, and runs a sample semantic search.

## Features

- Extract text from claim PDF files with PyMuPDF.
- Group extracted documents by claim ID.
- Combine and clean claim text for downstream retrieval.
- Split cleaned claim text into metadata-rich RAG chunks.
- Generate chunk validation reports and a chunk manifest.
- Store OpenAI embeddings in a persistent Chroma vector store.
- Run semantic search over indexed claim chunks.

## Project Structure

```text
.
├── main.py
├── requirements.txt
├── src/
│   ├── config/          # Environment and reusable app settings
│   ├── ingestion/       # PDF loading and claim text combining
│   ├── preprocessing/   # Text cleaning and chunking
│   └── rag/             # Chunk loading, embeddings, Chroma search
└── data/
	├── raw/             # Local input PDFs, not committed
	├── processed/       # Generated text, chunks, reports, vector store
	└── output/          # Optional generated outputs
```

## Requirements

- Python 3.12 or newer
- OpenAI API key
- Claim PDF files stored under `data/raw/`

Install dependencies from [requirements.txt](requirements.txt):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

Create a local `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
OPENAI_CHAT_MODEL=gpt-4o
```

The `.env` file is ignored by Git so secrets do not get pushed to GitHub.

## Usage

Place claim PDF folders under `data/raw/`, then run:

```powershell
python main.py
```

The pipeline will create generated files under `data/processed/`, including extracted text, combined claim text, cleaned claim text, chunk JSON files, chunk validation reports, a chunk manifest, and the persistent Chroma vector store.

The current sample query is defined in [main.py](main.py):

```python
sample_query = "What is the total claim amount?"
```

## Notes

- `data/raw/`, `data/processed/`, and `data/output/` are ignored because they can contain sensitive claim documents and generated artifacts.
- The vector store is rebuilt only when expected chunk IDs are missing from Chroma.
- The current implementation retrieves relevant chunks. A final answer generation step can be added on top of the retrieved context.
