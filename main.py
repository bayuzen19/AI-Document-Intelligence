from pathlib import Path
from src.ingestion.pdf_loader import combine_claim_texts, process_pdfs
from src.preprocessing.text_cleaner import clean_combined_claims
from src.preprocessing.text_chunker import chunk_cleaned_claim, validate_chunk_files
from src.rag.chunk_loader import load_all_chunks, save_chunk_manifest
from src.rag.vector_store import build_vector_store, print_search_results,search_vector_store
from src.config.settings import load_settings
def main():
    """Run the document pipeline from raw PDFs to cleaned claim text"""
    project_root    = Path(__file__).resolve().parent
    raw_dir         = project_root / "data" / "raw"
    processed_dir   = project_root / "data" / "processed"
    settings        = load_settings()
    
    
    #Step 1 : Extract text from each pdf and save one text file per document
    print("Starting PDF Ingestion...")
    output_files = process_pdfs(raw_dir=raw_dir, processed_dir=processed_dir)
    print(f"PDF ingestion completed. Files created: {len(output_files)}")
    
    # step 2: Combine all document text files that belong to the same claim
    print("Combining claim documents...")
    combined_files = combine_claim_texts(processed_dir=processed_dir)
    print(f"Claim document dombination completed. Files created: {len(combined_files)}")
    
    #step 3: clean the combined claim text for easier chunk and query
    print("Cleaning combined claim text")
    cleaned_files = clean_combined_claims(processed_dir=processed_dir)
    print(f"Text cleaning completed. Files created: {len(cleaned_files)}")
    
    #step 4: split cleaned claim files into smaller chunks for RAG retrieval
    print("Creating RAG-Ready text chunks...")
    chunk_files = chunk_cleaned_claim(processed_dir=processed_dir)
    print(f"text chunking completed. Files created: {len(chunk_files)}")
    
    #step 5 : validate chunk quality before embedding
    print("Validating text chunks...")
    report_files = validate_chunk_files(processed_dir=processed_dir)
    print(f"Chunk validation completed. Reports created: {len(report_files)}")
    
    # step 6 : Load chunk JSON files as the input for embeddings and vector storage
    print("Loading chunks for RAG...")
    chunks = load_all_chunks(processed_dir=processed_dir)
    manifest_path   = save_chunk_manifest(processed_dir=processed_dir, chunks=chunks)
    print(f"Rag chunk loading completed. Manifest created: {manifest_path is not None}")
    
    #step 7: convert chunks to embeddings and storing in chroma db
    print("Building vector store")
    vector_store_created = build_vector_store(settings=settings, chunks=chunks)
    print(f"Vector store created. Created or Updated: {vector_store_created}")
    
    #step 8 : Run a sample semantic search
    sample_query = "What is the total claim amount?"
    search_result = search_vector_store(settings=settings, query=sample_query)    
    print_search_results(query=sample_query, results=search_result)
    
    
if __name__ == "__main__":
    main()