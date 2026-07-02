import io
import re
from typing import Optional

try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    text = ""
    
    # Try pypdf first
    if HAS_PYPDF:
        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        except Exception:
            pass
            
    # Try pdfplumber as fallback
    if not text.strip() and HAS_PDFPLUMBER:
        try:
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception:
            pass
            
    # Ultimate fallback: decode as text (useful if mock text files are zipped instead of actual binary PDFs)
    if not text.strip():
        try:
            text = pdf_bytes.decode('utf-8', errors='ignore')
        except Exception:
            pass
            
    # Remove binary trash characters
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\xff]', '', text)
    # Normalize horizontal whitespace within each line, but preserve newlines
    lines = text.split('\n')
    lines = [re.sub(r'[^\S\n]+', ' ', line).strip() for line in lines]
    # Remove consecutive blank lines
    cleaned = []
    prev_blank = False
    for line in lines:
        if not line:
            if not prev_blank:
                cleaned.append('')
            prev_blank = True
        else:
            cleaned.append(line)
            prev_blank = False
    text = '\n'.join(cleaned).strip()
    
    return text
