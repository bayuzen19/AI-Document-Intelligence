import re
from pathlib import Path
import fitz  # PyMuPDF

# extract the Claim ID from the PDF file
def extract_claim_id(pdf_path: Path) -> str:
    #regex pattern to match claim id in the format CLM followed by digits, case-insensitive
    match = re.search(r'CLM\d+', str(pdf_path), re.IGNORECASE)
    
    if match:
        return match.group(0).upper()

    return "UNKNOWN_CLAIM_ID"

# extract text from the PDF file
def extract_text_from_pdf(pdf_path:Path) -> str:
    text_by_page = []
    
    # Use fitz to open the PDF and extract text from each page
    with fitz.open(pdf_path) as doc:
        for page_number, page in enumerate(doc,start=1):
            page_text = page.get_text()
            text_by_page.append(f"\n Number Page: {page_number} ---\n{page_text}")
    
    return "\n".join(text_by_page).strip()
            

def process_pdfs(raw_dir: Path, processed_dir: Path) -> list[Path]:
    
    processed_dir.mkdir(parents=True, exist_ok=True)
    text_output_dir = processed_dir / "extracted_text"
    pdf_files = sorted(raw_dir.rglob("*.pdf"))
    output_files = []
    
    if not pdf_files:
        print(f"No PDF files found in {raw_dir}")
        return output_files
    #start processing each pdf file
    for pdf_path in pdf_files:
        #group each pdf output by claim id
        claim_id = extract_claim_id(pdf_path)
        claim_output_dir = text_output_dir / claim_id
        claim_output_dir.mkdir(parents=True, exist_ok=True)
        output_path = claim_output_dir / f"{pdf_path.stem}.txt"
        
        if output_path.exists():
            print(f"Output file {output_path} already exists. Skipping {pdf_path}.")
            output_files.append(output_path)
            continue
        
        extract_text = extract_text_from_pdf(pdf_path)
        output_path.write_text(extract_text, encoding="utf-8")
        output_files.append(output_path)
        
        print(f"Processed {pdf_path} and saved extracted text to {output_path}")
    return output_files

# combine all text files into a single file for each claim id
def combine_claim_texts(processed_dir: Path) -> list[Path]:
    extracted_text_dir = processed_dir / "extracted_text"
    combined_output_dir = processed_dir / "combined_text"
    combined_output_dir.mkdir(parents=True, exist_ok=True)
    combined_files = []
    
    if not extracted_text_dir.exists():
        print(f"No extracted text directory found at {extracted_text_dir}")
        return combined_files

    claim_dirs = sorted(path for path in extracted_text_dir.iterdir() if path.is_dir())
    
    if not claim_dirs:
        print(f"No claim directories found in {extracted_text_dir}")
        return combined_files
    
    for claim_dir in claim_dirs:
        text_files = sorted(claim_dir.glob("*.txt"))
        
        if not text_files:
            print(f"No text files found in {claim_dir}")
            continue
        
        output_path = combined_output_dir / f"{claim_dir.name}.txt"
        
        if output_path.exists():
            print(f"Combined file {output_path} already exists. Skipping {claim_dir}.")
            combined_files.append(output_path)
            continue
        
        combined_parts = [f"CLAIM ID: {claim_dir.name}"]
        
        for text_file in text_files:
            #keep document boundaries
            document_text = text_file.read_text(encoding="utf-8")
            combined_parts.append(
                "\n".join(
                    [
                        "",
                        "="*80,
                        f"DOCUMENT: {text_file.stem}",
                        "="*80,
                        document_text
                    ]
                )
            )
        
        output_path.write_text("\n".join(combined_parts).strip(),encoding="utf-8")
        combined_files.append(output_path)
        print(f"Combined claim text created: {output_path}")
    
    return combined_files