"""Tests for HTML parsing, content cleaning, noise stripping, and evidence extraction."""

from app.agent.cleaner import HTMLContentCleaner

SYNTHETIC_SCHEME_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <title>Pradhan Mantri Awas Yojana - Housing for All</title>
    <style>.banner { color: red; }</style>
    <script>console.log("analytics tracking");</script>
</head>
<body>
    <header>
        <nav><a href="/home">Home</a> | <a href="/contact">Contact</a></nav>
    </header>
    <div class="cookie-banner">Please accept cookies.</div>

    <h1>Pradhan Mantri Awas Yojana (PMAY)</h1>
    <p>Pradhan Mantri Awas Yojana is a flagship mission of the Government of India implemented by MoHUA.</p>
    <p>The mission addresses urban housing shortage among the EWS/LIG and MIG categories including slum dwellers.</p>

    <h2>Key Benefits</h2>
    <ul>
        <li>Central assistance of up to Rs. 2.67 lakh for interest subsidy on home loans.</li>
        <li>Direct financial assistance of Rs. 1.5 lakh for house construction under BLC component.</li>
        <li>Houses with basic civic infrastructure: water, sanitation, electricity, kitchen.</li>
    </ul>

    <h2>Eligibility Criteria</h2>
    <p>Beneficiary family should not own a pucca house in any part of India.</p>

    <h2>Subsidy Breakdown</h2>
    <table>
        <tr>
            <th>Category</th>
            <th>Annual Household Income</th>
            <th>Max Interest Subsidy</th>
        </tr>
        <tr>
            <td>EWS / LIG</td>
            <td>Up to Rs. 6,00,000</td>
            <td>6.5% interest subsidy</td>
        </tr>
        <tr>
            <td>MIG-I</td>
            <td>Rs. 6,00,001 to Rs. 12,00,000</td>
            <td>4.0% interest subsidy</td>
        </tr>
    </table>

    <div class="scheme-actions">
        <a href="/apply/online" class="btn">Apply Online for PMAY Scheme</a>
        <a href="https://pmaymis.gov.in/guidelines.pdf">Download Guidelines</a>
    </div>

    <footer>
        <p>&copy; 2026 Ministry of Housing and Urban Affairs.</p>
    </footer>
</body>
</html>
"""


def test_cleaner_strips_scripts_styles_and_noise():
    """Verify script, style, header, footer, nav, and cookie banners are stripped."""
    cleaner = HTMLContentCleaner()
    cleaned = cleaner.clean(SYNTHETIC_SCHEME_HTML, "https://pmaymis.gov.in/scheme")

    assert "console.log" not in cleaned.clean_markdown
    assert "color: red" not in cleaned.clean_markdown
    assert "Please accept cookies" not in cleaned.clean_markdown
    assert "Ministry of Housing and Urban Affairs." not in cleaned.clean_markdown  # footer stripped
    assert "Home | Contact" not in cleaned.clean_markdown  # nav stripped


def test_cleaner_extracts_title_and_headings():
    """Verify page title and hierarchical headings are accurately extracted."""
    cleaner = HTMLContentCleaner()
    cleaned = cleaner.clean(SYNTHETIC_SCHEME_HTML, "https://pmaymis.gov.in/scheme")

    assert cleaned.page_title == "Pradhan Mantri Awas Yojana - Housing for All"
    heading_texts = [h["text"] for h in cleaned.headings]
    assert "Pradhan Mantri Awas Yojana (PMAY)" in heading_texts
    assert "Key Benefits" in heading_texts
    assert "Subsidy Breakdown" in heading_texts


def test_cleaner_extracts_table_markdown():
    """Verify HTML tables are converted to readable markdown format."""
    cleaner = HTMLContentCleaner()
    cleaned = cleaner.clean(SYNTHETIC_SCHEME_HTML, "https://pmaymis.gov.in/scheme")

    assert len(cleaned.tables_markdown) >= 1
    table_str = cleaned.tables_markdown[0]
    assert "| Category | Annual Household Income | Max Interest Subsidy |" in table_str
    assert "EWS / LIG" in table_str
    assert "6.5% interest subsidy" in table_str


def test_cleaner_extracts_candidate_links():
    """Verify scheme and apply links are resolved and categorized."""
    cleaner = HTMLContentCleaner()
    cleaned = cleaner.clean(SYNTHETIC_SCHEME_HTML, "https://pmaymis.gov.in/scheme")

    link_urls = [lnk.url for lnk in cleaned.candidate_links]
    assert "https://pmaymis.gov.in/apply/online" in link_urls
    assert "https://pmaymis.gov.in/guidelines.pdf" in link_urls


def test_cleaner_enforces_max_length_truncation():
    """Verify that very large documents are truncated with clear indicator."""
    cleaner = HTMLContentCleaner(max_length=500)
    huge_html = "<html><body><h1>Big Document</h1>" + ("<p>Detailed welfare scheme text here.</p>" * 100) + "</body></html>"
    cleaned = cleaner.clean(huge_html, "https://myscheme.gov.in/huge")

    assert cleaned.is_truncated is True
    assert "CONTENT TRUNCATED FOR LENGTH LIMIT" in cleaned.clean_markdown
    assert len(cleaned.clean_markdown) <= 600
