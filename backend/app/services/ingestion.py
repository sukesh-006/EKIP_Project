"""
Document parsing (PDF/DOCX/PPTX/XLSX) + text chunking.
Heavy/optional parser libraries are imported lazily per-function.
"""
from app.core.config import get_settings

settings = get_settings()

SUPPORTED_TYPES = {"pdf", "docx", "pptx", "xlsx"}


def extract_file_type(filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in SUPPORTED_TYPES:
        raise ValueError(f"Unsupported file type: .{ext}. Supported: {sorted(SUPPORTED_TYPES)}")
    return ext


def parse_pdf(data: bytes) -> list[tuple[int, str]]:
    """Returns list of (page_number, text). Falls back to OCR for pages with
    no extractable text (scanned documents)."""
    import io

    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text:
            text = _ocr_pdf_page(data, i)
        pages.append((i, text))
    return pages


def _ocr_pdf_page(data: bytes, page_number: int) -> str:
    """OCR fallback for scanned PDF pages via pytesseract + pdf2image.
    (Scoping decision: pytesseract instead of microsoft/trocr-base — no GPU
    required, Tesseract is a mature, widely-deployed OCR engine. Swap in
    TrOCR here if higher OCR accuracy on complex layouts is needed.)"""
    try:
        import pytesseract
        from pdf2image import convert_from_bytes

        images = convert_from_bytes(data, first_page=page_number, last_page=page_number)
        if not images:
            return ""
        return pytesseract.image_to_string(images[0])
    except Exception:  # noqa: BLE001 - OCR is best-effort
        return ""


def parse_docx(data: bytes) -> str:
    import io

    from docx import Document as DocxDocument

    doc = DocxDocument(io.BytesIO(data))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def parse_pptx(data: bytes) -> list[tuple[int, str]]:
    import io

    from pptx import Presentation

    prs = Presentation(io.BytesIO(data))
    slides = []
    for i, slide in enumerate(prs.slides, start=1):
        texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                texts.append(shape.text_frame.text)
        slides.append((i, "\n".join(t for t in texts if t.strip())))
    return slides


def parse_xlsx(data: bytes) -> str:
    import io

    from openpyxl import load_workbook

    wb = load_workbook(io.BytesIO(data), data_only=True, read_only=True)
    lines = []
    for sheet in wb.worksheets:
        lines.append(f"# Sheet: {sheet.title}")
        for row in sheet.iter_rows(values_only=True):
            cells = [str(c) for c in row if c is not None]
            if cells:
                lines.append(" | ".join(cells))
    return "\n".join(lines)


def chunk_text(text: str, chunk_size: int | None = None, overlap: int | None = None) -> list[str]:
    """Simple recursive-ish character chunker with overlap, splitting on
    paragraph boundaries where possible to keep chunks semantically coherent."""
    chunk_size = chunk_size or settings.CHUNK_SIZE
    overlap = overlap or settings.CHUNK_OVERLAP
    text = text.strip()
    if not text:
        return []

    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 1 <= chunk_size:
            current = f"{current}\n{para}" if current else para
        else:
            if current:
                chunks.append(current)
            if len(para) > chunk_size:
                # hard-split an overly long paragraph
                for i in range(0, len(para), chunk_size - overlap):
                    chunks.append(para[i:i + chunk_size])
                current = ""
            else:
                current = para
    if current:
        chunks.append(current)

    # apply overlap between consecutive chunks for retrieval continuity
    overlapped = []
    for i, c in enumerate(chunks):
        if i == 0:
            overlapped.append(c)
        else:
            tail = chunks[i - 1][-overlap:] if overlap else ""
            overlapped.append(f"{tail} {c}".strip())
    return overlapped


def extract_document_text(file_type: str, data: bytes) -> list[tuple[int | None, str]]:
    """Unified entrypoint. Returns list of (page_number_or_None, text)."""
    if file_type == "pdf":
        return parse_pdf(data)
    if file_type == "pptx":
        return parse_pptx(data)
    if file_type == "docx":
        return [(None, parse_docx(data))]
    if file_type == "xlsx":
        return [(None, parse_xlsx(data))]
    raise ValueError(f"Unsupported file type: {file_type}")
