"""PDF Document and Official Guideline Parser for GovSchemes AI Agent.

Complies with Section 5.2 and Section 6 of the Requirements Specification:
Extracts document metadata (title, issuer, publication/effective dates, page/section references),
computes content hashes, and extracts text from official gazettes and scheme guidelines.
"""

import hashlib
import io
import re
from datetime import UTC, datetime
from typing import Any

import pypdf
from pydantic import BaseModel, Field

from app.core.logging import get_logger

logger = get_logger(__name__)


def get_utc_now() -> datetime:
    """Return timezone-aware current UTC time."""
    return datetime.now(UTC)


class PDFPageExcerpt(BaseModel):
    """Structured excerpt from an individual PDF page."""

    page_number: int
    text: str
    char_count: int
    section_title: str | None = None


class PDFDocumentMetadata(BaseModel):
    """Structured metadata and content extracted from an official government PDF."""

    document_url: str
    title: str
    issuer: str | None = None
    publication_date: str | None = None
    effective_date: str | None = None
    total_pages: int = 0
    content_hash: str
    pages: list[PDFPageExcerpt] = Field(default_factory=list)
    full_text: str = ""
    is_encrypted: bool = False
    parse_status: str = "success"  # success, encrypted, malformed, empty
    error_message: str | None = None
    extracted_at: datetime = Field(default_factory=get_utc_now)


class PDFGuidelineParser:
    """Extracts text, metadata, and structured excerpts from official government PDF documents."""

    def __init__(self, max_pages: int = 50, max_chars_per_page: int = 10_000):
        self.max_pages = max_pages
        self.max_chars_per_page = max_chars_per_page

    def parse_pdf_bytes(self, pdf_bytes: bytes, document_url: str) -> PDFDocumentMetadata:
        """Parse raw PDF byte content into structured metadata and text excerpts."""
        if not pdf_bytes:
            return PDFDocumentMetadata(
                document_url=document_url,
                title="Empty Document",
                content_hash=hashlib.sha256(b"").hexdigest(),
                parse_status="empty",
                error_message="Provided byte payload is empty.",
            )

        content_hash = hashlib.sha256(pdf_bytes).hexdigest()

        try:
            stream = io.BytesIO(pdf_bytes)
            reader = pypdf.PdfReader(stream)
        except (pypdf.errors.PdfReadError, ValueError, OSError, TypeError, KeyError, IndexError) as e:
            logger.warning("Failed to initialize PDFReader for '%s': %s", document_url, e)
            return PDFDocumentMetadata(
                document_url=document_url,
                title="Malformed PDF",
                content_hash=content_hash,
                parse_status="malformed",
                error_message=f"PDF parsing error: {type(e).__name__} - {e}",
            )
        except Exception as e:  # noqa: BLE001
            # Fallback catch-all to prevent unhandled binary crash on unusual PDF encodings
            logger.warning("Unexpected error initializing PDFReader for '%s': %s", document_url, e)
            return PDFDocumentMetadata(
                document_url=document_url,
                title="Malformed PDF",
                content_hash=content_hash,
                parse_status="malformed",
                error_message=f"PDF parsing error: {type(e).__name__} - {e}",
            )

        if reader.is_encrypted:
            return PDFDocumentMetadata(
                document_url=document_url,
                title="Encrypted Document",
                content_hash=content_hash,
                is_encrypted=True,
                parse_status="encrypted",
                error_message="Document is password protected or encrypted.",
            )

        # 1. Metadata extraction
        info: dict[str, Any] = reader.metadata or {}
        raw_title = info.get("/Title") or ""
        issuer = info.get("/Author") or info.get("/Creator") or None
        creation_date = info.get("/CreationDate") or None

        pages_excerpts: list[PDFPageExcerpt] = []
        full_text_chunks: list[str] = []
        total_pages = len(reader.pages)
        pages_to_process = min(total_pages, self.max_pages)

        # 2. Page text extraction
        for idx in range(pages_to_process):
            page_num = idx + 1
            try:
                page_obj = reader.pages[idx]
                page_text = page_obj.extract_text() or ""
                page_text = page_text.strip()[: self.max_chars_per_page]

                # Identify section headings (e.g. lines starting with Section, Chapter, Scheme Guidelines)
                section_match = re.search(r"(?i)^(?:Section|Chapter|Clause|\d+\.)\s+([^\n]{5,80})", page_text, re.MULTILINE)
                section_title = section_match.group(1).strip() if section_match else None

                pages_excerpts.append(
                    PDFPageExcerpt(
                        page_number=page_num,
                        text=page_text,
                        char_count=len(page_text),
                        section_title=section_title,
                    )
                )
                if page_text:
                    full_text_chunks.append(f"--- [Page {page_num}] ---\n{page_text}")
            except (pypdf.errors.PdfReadError, ValueError, OSError, TypeError, KeyError, IndexError) as page_err:
                logger.debug("Known error extracting text on page %d: %s", page_num, page_err)
            except Exception as page_err:  # noqa: BLE001
                # Per-page error isolation ensures a single corrupted page stream does not fail the entire document
                logger.debug("Failed extracting text on page %d: %s", page_num, page_err)

        full_text = "\n\n".join(full_text_chunks)

        # 3. Document title fallback: if metadata title missing, grab first non-empty line
        title = raw_title.strip() if isinstance(raw_title, str) and raw_title.strip() else ""
        if not title and full_text_chunks:
            first_lines = [line.strip() for line in full_text_chunks[0].split("\n") if line.strip() and not line.startswith("---")]
            if first_lines:
                title = first_lines[0][:150]

        if not title:
            title = document_url.split("/")[-1].replace(".pdf", "").replace("-", " ").title()

        # 4. Date extraction heuristics
        effective_date = None
        date_match = re.search(
            r"(?i)(?:effective(?:\s+from)?|w\.e\.f\.?|notification\s+date|dated?)\s*:?\s*(\d{1,2}[\/\-\.][A-Za-z0-9]+[\/\-\.]\d{2,4}|\d{1,2}\s+[A-Za-z]+\s+\d{4})",
            full_text[:4000],
        )
        if date_match:
            effective_date = date_match.group(1)

        return PDFDocumentMetadata(
            document_url=document_url,
            title=title,
            issuer=str(issuer) if issuer else None,
            publication_date=str(creation_date) if creation_date else None,
            effective_date=effective_date,
            total_pages=total_pages,
            content_hash=content_hash,
            pages=pages_excerpts,
            full_text=full_text,
            parse_status="success",
        )


# Global singleton instance
default_pdf_parser = PDFGuidelineParser()
