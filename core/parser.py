import fitz
from pathlib import Path

def extract_text_from_pdf(file_path: Path) -> str:
    """
    This function extracts and cleans the raw text from a dense FNOL PDF document.
    """
    try:
        # Opening the document
        doc = fitz.open(file_path)
        text_blocks = []

        # Intrating through the document
        for page in doc:
            # get_text("text") extracts text in reading order
            text_blocks.append(page.get_text("text"))
        
        doc.close()

        # Joining all the pages
        raw_text = "\n".join(text_blocks)

        # Cleaning up the output to optimize the LLM token usage & reading comprehension
        # This line removes the excessive empty lines common on the scraped PDF forms
        cleaned_text = "\n".join([line for line in raw_text.splitlines() if line.strip()])

        return cleaned_text
    
    except Exception as e:
        raise RuntimeError(f"Failed to parse the PDF {file_path.name}: {e}")