"""
utils/pdf_parser.py
------------------------------------------------------------------
Handles raw text extraction from uploaded resumes — PDF (via
pdfplumber) and DOCX (via python-docx). Kept deliberately dumb
(no AI here) — structured understanding of the extracted text
happens later, in modules/resume_intake.py, via the LLM.
------------------------------------------------------------------
"""

import io
import pdfplumber
import docx as docx_lib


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


def extract_text_from_docx(uploaded_file) -> str:
    """
    Accepts a Streamlit UploadedFile (.docx) and returns concatenated
    plain text from all paragraphs and table cells.
    """
    try:
        document = docx_lib.Document(io.BytesIO(uploaded_file.read()))
        uploaded_file.seek(0)  # reset pointer in case it's read again

        text_chunks = [p.text for p in document.paragraphs if p.text.strip()]
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_chunks.append(cell.text)

        text = "\n".join(text_chunks).strip()
        return text if text else "[NO_TEXT_EXTRACTED]"
    except Exception as e:
        return f"[DOCX_PARSE_ERROR] {e}"


def extract_resume_text(uploaded_file) -> str:
    """
    Format-dispatching helper: routes a Streamlit UploadedFile to the
    right extractor based on its extension, so calling modules don't
    need to know which parser backs which file type.
    """
    filename = uploaded_file.name.lower()
    if filename.endswith(".docx"):
        return extract_text_from_docx(uploaded_file)
    if filename.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file)
    return "[UNSUPPORTED_FILE_TYPE]"
