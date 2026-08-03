import logging
import io
import PyPDF2
import docx

logger = logging.getLogger("persona-ai-parser")

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text content from raw PDF bytes using PyPDF2."""
    text = ""
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    except Exception as e:
        logger.error(f"Failed to parse PDF: {e}")
    return text

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract text content from raw DOCX bytes using python-docx."""
    text = ""
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        for para in doc.paragraphs:
            if para.text:
                text += para.text + "\n"
    except Exception as e:
        logger.error(f"Failed to parse DOCX: {e}")
    return text

def extract_text(filename: str, file_bytes: bytes) -> str:
    """Extract text from file based on file extension."""
    ext = filename.split(".")[-1].lower()
    if ext == "pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in ["docx", "doc"]:
        return extract_text_from_docx(file_bytes)
    else:
        # Fallback to UTF-8 text decoding
        try:
            return file_bytes.decode("utf-8", errors="ignore")
        except Exception as e:
            logger.error(f"Failed to decode text file {filename}: {e}")
            return ""
