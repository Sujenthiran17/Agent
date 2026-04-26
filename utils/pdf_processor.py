import PyPDF2
import io


def extract_text_from_pdf(uploaded_file) -> str:
    """Extract all text from an uploaded PDF file object."""
    text = ""
    try:
        uploaded_file.seek(0)
        file_bytes = uploaded_file.read()
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        for page_num, page in enumerate(pdf_reader.pages):
            page_text = page.extract_text()
            if page_text:
                text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
    except Exception as e:
        raise Exception(f"Error reading PDF: {str(e)}")
    return text.strip()


def extract_text_from_txt(uploaded_file) -> str:
    """Extract text from an uploaded plain text file."""
    try:
        uploaded_file.seek(0)
        return uploaded_file.read().decode("utf-8")
    except Exception as e:
        raise Exception(f"Error reading text file: {str(e)}")


def extract_text(uploaded_file) -> str:
    """Auto-detect file type and extract text."""
    filename = uploaded_file.name.lower()
    if filename.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file)
    elif filename.endswith(".txt"):
        return extract_text_from_txt(uploaded_file)
    else:
        raise ValueError(f"Unsupported file type: {filename}. Please upload a PDF or TXT file.")
