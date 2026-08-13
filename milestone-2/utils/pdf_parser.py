"""
utils/pdf_parser.py
------------------------------------------------------------------
Handles raw text extraction from uploaded PDF resumes using
pdfplumber. Kept deliberately dumb (no AI here) — structured
understanding of the extracted text happens later, in
modules/resume_parser.py, via the LLM.
------------------------------------------------------------------
"""

import io
import pdfplumber


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Accepts a Streamlit UploadedFile and returns concatenated
    plain text from all pages. Falls back to an empty string
    (with a warning marker) if extraction fails, e.g. for
    scanned/image-only PDFs.
    """
    try:
        text_chunks = []
        with pdfplumber.open(io.BytesIO(uploaded_file.read())) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_chunks.append(page_text)
        uploaded_file.seek(0)  # reset pointer in case it's read again
        text = "\n".join(text_chunks).strip()
        return text if text else "[NO_TEXT_EXTRACTED]"
    except Exception as e:
        return f"[PDF_PARSE_ERROR] {e}"
