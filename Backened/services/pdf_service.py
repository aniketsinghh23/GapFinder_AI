import os
import re
from typing import List, Dict

import fitz  # PyMuPDF


def extract_pages(file_path: str) -> List[Dict]:
    """Extract text and page numbers from PDF or TXT study materials."""
    ext = os.path.splitext(file_path)[1].lower()
    pages: List[Dict] = []

    if ext == ".pdf":
        with fitz.open(file_path) as doc:
            for idx, page in enumerate(doc, start=1):
                text = page.get_text("text").strip()
                if text:
                    pages.append({"page": idx, "text": text})
    else:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read().strip()
        # Split long TXT files into logical ~1800-char pseudo-pages
        step = 1800
        for i in range(0, max(len(content), 1), step):
            chunk = content[i : i + step].strip()
            if chunk:
                pages.append({"page": (i // step) + 1, "text": chunk})

    return pages


def _detect_section(text: str, fallback: str) -> str:
    """Infer a section heading from the first short title-like line."""
    for line in text.splitlines()[:5]:
        cleaned = line.strip()
        if 4 <= len(cleaned) <= 80 and not cleaned.endswith("."):
            return re.sub(r"\s+", " ", cleaned)
    return fallback


def chunk_pages(pages: List[Dict], chunk_size: int = 650, overlap: int = 100) -> List[Dict]:
    """Split extracted pages into overlapping searchable chunks with metadata."""
    chunks: List[Dict] = []
    for page_item in pages:
        page_num = page_item["page"]
        raw = re.sub(r"\s+", " ", page_item["text"]).strip()
        section = _detect_section(page_item["text"], f"Page {page_num}")
        if len(raw) <= chunk_size:
            chunks.append(
                {
                    "page_number": page_num,
                    "section_title": section,
                    "content": raw,
                }
            )
            continue

        start = 0
        while start < len(raw):
            end = min(start + chunk_size, len(raw))
            segment = raw[start:end].strip()
            if segment:
                chunks.append(
                    {
                        "page_number": page_num,
                        "section_title": section,
                        "content": segment,
                    }
                )
            if end == len(raw):
                break
            start = max(end - overlap, start + 1)

    return chunks
