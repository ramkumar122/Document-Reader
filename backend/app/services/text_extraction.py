from typing import Tuple, List

import fitz  # PyMuPDF
from docx import Document as DocxDocument
from openpyxl import load_workbook


def extract_text_from_file(path: str, content_type: str | None = None) -> Tuple[str, str | None]:
    """
    Returns (text, page_range). Supports text, PDF, DOC, DOCX, and Excel files.
    """
    file_ext = path.lower().split('.')[-1]

    # Text files
    if content_type and content_type.startswith("text/") or file_ext == "txt":
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read(), None
    
    # PDF files
    elif file_ext == "pdf":
        doc = fitz.open(path)
        text = ""
        page_count = doc.page_count
        for page in doc:
            text += page.get_text()
        doc.close()
        return text, f"1-{page_count}" if text else None

    # Word documents
    elif file_ext in ["docx", "doc"]:
        doc = DocxDocument(path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text, None

    # Excel files
    elif file_ext in ["xlsx", "xls"]:
        wb = load_workbook(path, data_only=True)
        text = ""
        for sheet_name in wb.sheetnames:
            sheet = wb[sheet_name]
            text += f"\n--- Sheet: {sheet_name} ---\n"
            for row in sheet.iter_rows(values_only=True):
                row_text = "\t".join(
                    [str(cell) if cell is not None else "" for cell in row],
                )
                if row_text.strip():
                    text += row_text + "\n"
        return text, None

    raise ValueError(f"Unsupported file type: {file_ext}")


def extract_text_by_page(
    path: str,
    content_type: str | None = None,
) -> Tuple[List[Tuple[int, str]], int | None]:
    """
    Returns ([(page_num, text), ...], total_pages).
    PDF: one per page. Others: (1, full_text), total_pages None.
    """
    file_ext = path.lower().split(".")[-1]

    if file_ext == "pdf":
        doc = fitz.open(path)
        total = doc.page_count
        pages = []
        for i in range(total):
            page = doc.load_page(i)
            pages.append((i + 1, page.get_text()))
        doc.close()
        return pages, total

    # Non-PDF: single block
    text, _ = extract_text_from_file(path, content_type)
    return [(1, text)], None
