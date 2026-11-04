"""Unit tests for PDF Document and Official Guideline Parser (Section 5.2 & Section 6)."""

import io

import pypdf

from app.agent.pdf_parser import PDFGuidelineParser


def test_pdf_parser_empty_payload() -> None:
    parser = PDFGuidelineParser()
    result = parser.parse_pdf_bytes(b"", "https://example.gov.in/doc.pdf")
    assert result.parse_status == "empty"
    assert result.total_pages == 0
    assert result.content_hash is not None


def test_pdf_parser_malformed_bytes() -> None:
    parser = PDFGuidelineParser()
    result = parser.parse_pdf_bytes(b"This is not a real PDF document", "https://example.gov.in/bad.pdf")
    assert result.parse_status == "malformed"
    assert result.error_message is not None
    assert "error" in result.error_message.lower()


def test_pdf_parser_synthetic_pdf() -> None:
    # Build a minimal valid PDF in memory using pypdf
    writer = pypdf.PdfWriter()
    writer.add_blank_page(width=612, height=792)

    writer.add_metadata({
        "/Title": "PM National Green Energy Subsidy Guidelines",
        "/Author": "Ministry of New and Renewable Energy",
    })

    pdf_stream = io.BytesIO()
    writer.write(pdf_stream)
    pdf_bytes = pdf_stream.getvalue()

    parser = PDFGuidelineParser()
    result = parser.parse_pdf_bytes(pdf_bytes, "https://mnre.gov.in/solar.pdf")

    assert result.parse_status == "success"
    assert result.title == "PM National Green Energy Subsidy Guidelines"
    assert result.issuer == "Ministry of New and Renewable Energy"
    assert result.total_pages == 1
    assert len(result.content_hash) == 64  # SHA256 length


def test_pdf_parser_encrypted_pdf() -> None:
    writer = pypdf.PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.encrypt("confidential_pass")

    pdf_stream = io.BytesIO()
    writer.write(pdf_stream)
    pdf_bytes = pdf_stream.getvalue()

    parser = PDFGuidelineParser()
    result = parser.parse_pdf_bytes(pdf_bytes, "https://example.gov.in/locked.pdf")

    assert result.is_encrypted is True
    assert result.parse_status == "encrypted"
    assert result.total_pages == 0
