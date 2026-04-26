import PyPDF2
import io


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract all text from a PDF file bytes."""
    text = ""
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        for page_num, page in enumerate(pdf_reader.pages):
            page_text = page.extract_text()
            if page_text:
                text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
    except Exception as e:
        raise Exception(f"Error reading PDF: {str(e)}")
    return text.strip()


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Extract text from a plain text file."""
    try:
        return file_bytes.decode("utf-8")
    except Exception as e:
        raise Exception(f"Error reading text file: {str(e)}")


def extract_text(filename: str, file_bytes: bytes) -> str:
    """Auto-detect file type and extract text."""
    filename = filename.lower()
    if filename.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif filename.endswith(".txt"):
        return extract_text_from_txt(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {filename}. Please upload a PDF or TXT file.")
