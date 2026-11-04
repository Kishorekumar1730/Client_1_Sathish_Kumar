"""HTML extraction and content cleaning service for GovSchemes AI Agent.

Uses BeautifulSoup4 to strip scripts, styles, navigation, footers, and noise while preserving
titles, headings, paragraphs, bullet lists, data tables, candidate scheme links, and evidentiary excerpts.
"""

import re
from datetime import UTC, datetime

from bs4 import BeautifulSoup, Tag
from pydantic import BaseModel, Field

from app.agent.fetcher import resolve_relative_url
from app.core.logging import get_logger

logger = get_logger(__name__)


def get_utc_now() -> datetime:
    """Return timezone-aware current UTC time."""
    return datetime.now(UTC)


# Noise HTML tags to remove completely
NOISE_TAGS = {
    "script",
    "style",
    "noscript",
    "iframe",
    "header",
    "footer",
    "nav",
    "aside",
    "svg",
    "canvas",
    "form",
    "button",
    "input",
    "select",
    "textarea",
    "dialog",
}

# Regex to match common disclaimer, cookie, or navigation CSS classes/IDs
NOISE_CLASS_PATTERNS = re.compile(
    r"(?i)(cookie|banner|modal|popup|advertisement|sidebar|breadcrumb|pagination|share-buttons|social-media)"
)

# Maximum characters allowed in structured LLM text to avoid context overload
MAX_CLEANED_TEXT_LENGTH = 50_000


class CandidateLink(BaseModel):
    """Link extracted from page that may reference a government scheme or application."""

    url: str
    text: str
    is_external: bool = False


class CleanedWebpage(BaseModel):
    """Structured extraction of relevant content from a government webpage."""

    source_url: str
    page_title: str
    headings: list[dict[str, str]] = Field(default_factory=list)
    paragraphs: list[str] = Field(default_factory=list)
    list_items: list[str] = Field(default_factory=list)
    tables_markdown: list[str] = Field(default_factory=list)
    candidate_links: list[CandidateLink] = Field(default_factory=list)
    clean_markdown: str
    evidence_snippets: list[str] = Field(default_factory=list)
    retrieval_timestamp: datetime = Field(default_factory=get_utc_now)
    raw_char_count: int = 0
    cleaned_char_count: int = 0
    is_truncated: bool = False


class HTMLContentCleaner:
    """Parses raw HTML, removes boilerplates, and constructs clean text for AI extraction."""

    def __init__(self, max_length: int = MAX_CLEANED_TEXT_LENGTH):
        self.max_length = max_length

    def clean(self, raw_html: str, source_url: str) -> CleanedWebpage:
        """Process raw HTML into structured, sanitized content and markdown."""
        if not raw_html or not isinstance(raw_html, str):
            return CleanedWebpage(
                source_url=source_url,
                page_title="",
                clean_markdown="",
                raw_char_count=0,
                cleaned_char_count=0,
            )

        raw_char_count = len(raw_html)
        soup = BeautifulSoup(raw_html, "html.parser")

        # 1. Remove noise elements
        for tag_name in NOISE_TAGS:
            for el in soup.find_all(tag_name):
                el.decompose()

        # Remove elements with noise classes/IDs
        for el in soup.find_all(attrs={"class": NOISE_CLASS_PATTERNS}):
            el.decompose()
        for el in soup.find_all(attrs={"id": NOISE_CLASS_PATTERNS}):
            el.decompose()

        # 2. Extract page title
        page_title = self._extract_title(soup)

        # 3. Extract candidate links before further decomposition
        candidate_links = self._extract_candidate_links(soup, source_url)

        # 4. Extract headings
        headings: list[dict[str, str]] = []
        for h in soup.find_all(["h1", "h2", "h3", "h4"]):
            htext = h.get_text(separator=" ", strip=True)
            if htext and len(htext) > 2:
                headings.append({"level": h.name, "text": htext})

        # 5. Extract tables into markdown format
        tables_markdown = self._extract_tables(soup)

        # 6. Extract lists
        list_items: list[str] = []
        for ul in soup.find_all(["ul", "ol"]):
            items = [li.get_text(separator=" ", strip=True) for li in ul.find_all("li", recursive=False)]
            clean_items = [it for it in items if len(it) > 3]
            list_items.extend(clean_items)

        # 7. Extract paragraphs
        paragraphs: list[str] = []
        for p in soup.find_all("p"):
            ptext = p.get_text(separator=" ", strip=True)
            if ptext and len(ptext) > 15:
                paragraphs.append(ptext)

        # 8. Assemble structured clean markdown for LLM consumption
        markdown_blocks: list[str] = []
        if page_title:
            markdown_blocks.append(f"# {page_title}\n")

        # Combine headings and content in order
        for el in soup.find_all(["h1", "h2", "h3", "h4", "p", "ul", "ol", "table"]):
            if el.name in ("h1", "h2", "h3", "h4"):
                txt = el.get_text(separator=" ", strip=True)
                if txt:
                    hashes = "#" * int(el.name[1])
                    markdown_blocks.append(f"\n{hashes} {txt}\n")
            elif el.name == "p":
                txt = el.get_text(separator=" ", strip=True)
                if txt and len(txt) > 15:
                    markdown_blocks.append(f"{txt}\n")
            elif el.name in ("ul", "ol"):
                items = [li.get_text(separator=" ", strip=True) for li in el.find_all("li", recursive=False)]
                for it in items:
                    if len(it) > 3:
                        markdown_blocks.append(f"- {it}")
                markdown_blocks.append("")
            elif el.name == "table":
                t_md = self._table_to_markdown(el)
                if t_md:
                    markdown_blocks.append(f"\n{t_md}\n")

        clean_markdown = "\n".join(markdown_blocks).strip()
        # Collapse excessive newlines
        clean_markdown = re.sub(r"\n{3,}", "\n\n", clean_markdown)

        # Enforce maximum text length
        is_truncated = False
        if len(clean_markdown) > self.max_length:
            clean_markdown = clean_markdown[: self.max_length] + "\n\n...[CONTENT TRUNCATED FOR LENGTH LIMIT]..."
            is_truncated = True

        # Extract evidence snippets (paragraphs and bullet points > 30 chars)
        evidence_snippets: list[str] = []
        for p in paragraphs:
            if len(p) >= 30:
                evidence_snippets.append(p)
        for li in list_items:
            if len(li) >= 30:
                evidence_snippets.append(li)

        return CleanedWebpage(
            source_url=source_url,
            page_title=page_title,
            headings=headings,
            paragraphs=paragraphs[:50],  # Bound to avoid runaway memory
            list_items=list_items[:100],
            tables_markdown=tables_markdown[:10],
            candidate_links=candidate_links[:50],
            clean_markdown=clean_markdown,
            evidence_snippets=evidence_snippets[:30],
            raw_char_count=raw_char_count,
            cleaned_char_count=len(clean_markdown),
            is_truncated=is_truncated,
        )

    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract the best candidate page title."""
        title_tag = soup.find("title")
        if title_tag and title_tag.string:
            return title_tag.string.strip()

        og_title = soup.find("meta", attrs={"property": "og:title"})
        if og_title and og_title.get("content"):
            return og_title["content"].strip()

        h1 = soup.find("h1")
        if h1:
            return h1.get_text(separator=" ", strip=True)

        return ""

    def _extract_candidate_links(self, soup: BeautifulSoup, base_url: str) -> list[CandidateLink]:
        """Extract links that likely point to schemes, guidelines, or applications."""
        candidate_links: list[CandidateLink] = []
        seen_urls = set()

        scheme_keywords = re.compile(
            r"(?i)(scheme|yojana|guideline|apply|portal|service|loan|subsidy|beneficiary|eligibility|download)"
        )

        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
                continue

            link_text = a.get_text(separator=" ", strip=True)
            # Check if link text or href looks like a scheme or application link
            if scheme_keywords.search(link_text) or scheme_keywords.search(href):
                full_url = resolve_relative_url(base_url, href)
                if full_url and full_url not in seen_urls:
                    seen_urls.add(full_url)
                    candidate_links.append(
                        CandidateLink(
                            url=full_url,
                            text=link_text or "Scheme Reference",
                            is_external=not full_url.startswith(base_url),
                        )
                    )

        return candidate_links

    def _extract_tables(self, soup: BeautifulSoup) -> list[str]:
        """Extract HTML tables as formatted markdown strings."""
        tables_md = []
        for table in soup.find_all("table"):
            t_md = self._table_to_markdown(table)
            if t_md:
                tables_md.append(t_md)
        return tables_md

    def _table_to_markdown(self, table: Tag) -> str | None:
        """Convert a single BeautifulSoup table tag to markdown."""
        rows = table.find_all("tr")
        if not rows:
            return None

        md_rows: list[str] = []
        for i, row in enumerate(rows):
            cells = row.find_all(["th", "td"])
            cell_texts = [re.sub(r"\s+", " ", c.get_text(strip=True)) for c in cells]
            if not any(cell_texts):
                continue
            row_str = "| " + " | ".join(cell_texts) + " |"
            md_rows.append(row_str)

            # Insert separator after header row
            if i == 0 and len(cell_texts) > 0:
                sep = "| " + " | ".join(["---"] * len(cell_texts)) + " |"
                md_rows.append(sep)

        return "\n".join(md_rows) if len(md_rows) > 1 else None


# Global singleton cleaner instance
default_cleaner = HTMLContentCleaner()
