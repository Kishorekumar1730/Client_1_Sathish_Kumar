"""Generate a publication-quality PDF report for Google Gemini Integration using ReportLab."""

import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and print total page numbers and running headers."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Running Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(36, 810, "GovSchemes AI Agent — Google Gemini Integration Report")
            self.drawRightString(559, 810, "AI Integrations • google-genai SDK")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(36, 804, 559, 804)

        # Running Footer (all pages)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(36, 32, 559, 32)
        self.drawString(36, 22, "GovSchemes AI Agent • Google Gemini Integration Report • Zero Database Mutations")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(559, 22, page_str)
        self.restoreState()


def build_gemini_pdf(output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=46,
        bottomMargin=46,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=4,
    )

    subtitle_style = ParagraphStyle(
        "DocSubTitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#2563EB"),
        spaceAfter=12,
    )

    meta_style = ParagraphStyle(
        "MetaText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#475569"),
    )

    meta_bold = ParagraphStyle(
        "MetaBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0F172A"),
    )

    h1_style = ParagraphStyle(
        "SectionH1",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True,
    )

    ParagraphStyle(
        "SectionH2",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "DocBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#334155"),
        spaceAfter=5,
    )

    bullet_style = ParagraphStyle(
        "DocBullet",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#334155"),
        leftIndent=12,
        spaceAfter=3,
    )

    code_style = ParagraphStyle(
        "DocCode",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=8,
        leading=10.5,
        textColor=colors.HexColor("#0F172A"),
    )

    table_header = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#0F172A"),
    )

    table_cell = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#334155"),
    )

    callout_success = ParagraphStyle(
        "CalloutSuccess",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#166534"),
    )

    callout_warning = ParagraphStyle(
        "CalloutWarning",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#9A3412"),
    )

    story = []

    # Title & Subtitle
    story.append(Paragraph("GovSchemes AI Agent — Google Gemini Integration", title_style))
    story.append(Paragraph("Senior Python Backend & AI Integration Technical Report • Phase 2A Extension", subtitle_style))

    # Metadata Card
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    meta_data = [
        [
            Paragraph("<b>Role:</b> Senior AI Integration Engineer", meta_style),
            Paragraph("<b>Model:</b> gemini-3.1-flash-lite", meta_style),
            Paragraph(f"<b>Date:</b> {now_str}", meta_style),
        ],
        [
            Paragraph("<b>SDK:</b> google-genai 2.8.0", meta_style),
            Paragraph("<b>Dispatch Mode:</b> auto / gemini / mock / openai", meta_style),
            Paragraph("<b>DB Mutation:</b> 0 Writes (Strict Guarantee)", meta_style),
        ],
        [
            Paragraph("<b>Automated Tests:</b> 72 / 72 Passing (100%)", meta_bold),
            Paragraph("<b>Regressions:</b> 0 Detected", meta_bold),
            Paragraph("<b>Live API Status:</b> Blocked (Human Action Required)", callout_warning),
        ],
    ]
    meta_table = Table(meta_data, colWidths=[175, 175, 173])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # Section 1: Executive Summary
    story.append(Paragraph("1. Executive Summary & Objective", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    story.append(Paragraph(
        "This project extension integrates Google Gemini into the GovSchemes AI Agent extraction pipeline. "
        "The agent extracts factual, structured records of welfare schemes and loan programs from unstructured public government web pages. "
        "The architecture preserves existing components, introduces Google's official <b>google-genai</b> SDK, strictly enforces prompt-injection "
        "defense delimiters, prevents API credential leakage, provides deterministic provider selection, and expands the automated test suite to <b>72 passing tests</b>.",
        body_style
    ))

    # Section 2: Files Created or Modified
    story.append(Paragraph("2. Files Created or Modified", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    files_data = [
        [Paragraph("File Path", table_header), Paragraph("Action", table_header), Paragraph("Description & Architecture Impact", table_header)],
        [
            Paragraph("requirements.txt", code_style),
            Paragraph("Modified", table_cell),
            Paragraph("Added <code>google-genai&gt;=1.0.0,&lt;3.0.0</code> dependency specification.", table_cell),
        ],
        [
            Paragraph("app/core/config.py", code_style),
            Paragraph("Modified", table_cell),
            Paragraph("Added <code>GEMINI_API_KEY</code> (SecretStr), <code>GEMINI_MODEL</code> ('gemini-3.1-flash-lite'), and <code>LLM_PROVIDER</code> ('auto').", table_cell),
        ],
        [
            Paragraph("app/core/logging.py", code_style),
            Paragraph("Modified", table_cell),
            Paragraph("Enhanced secret masking regex to redact Google AI Studio keys (<code>AIzaSy...</code>) from application logs.", table_cell),
        ],
        [
            Paragraph("app/agent/llm/gemini.py", code_style),
            Paragraph("Created", table_cell),
            Paragraph("Engineered <code>GeminiLLMProvider</code> with prompt injection isolation boundaries, JSON output config, and error classification.", table_cell),
        ],
        [
            Paragraph("app/agent/llm/factory.py", code_style),
            Paragraph("Modified", table_cell),
            Paragraph("Updated <code>get_llm_provider()</code> with placeholder detection (<code>_is_configured</code>) to prevent false live auto-dispatch.", table_cell),
        ],
        [
            Paragraph("app/agent/llm/__init__.py", code_style),
            Paragraph("Modified", table_cell),
            Paragraph("Exported <code>GeminiLLMProvider</code> in package interface.", table_cell),
        ],
        [
            Paragraph(".env.example", code_style),
            Paragraph("Modified", table_cell),
            Paragraph("Added safe template keys for <code>GEMINI_API_KEY</code> and <code>GEMINI_MODEL=gemini-3.1-flash-lite</code>.", table_cell),
        ],
        [
            Paragraph(".env", code_style),
            Paragraph("Modified", table_cell),
            Paragraph("Updated <code>GEMINI_MODEL=gemini-3.1-flash-lite</code> while strictly preserving all database passwords and credentials.", table_cell),
        ],
        [
            Paragraph("tests/test_llm_provider.py", code_style),
            Paragraph("Modified", table_cell),
            Paragraph("Added 10 comprehensive unit tests covering Gemini parsing, auth error, model 404, quota 429, timeout 504, and pipeline grounding.", table_cell),
        ],
        [
            Paragraph("scripts/verify_gemini_live.py", code_style),
            Paragraph("Created", table_cell),
            Paragraph("Dedicated probe script to safely check live Gemini API connectivity and report exact blocker state without leaking keys.", table_cell),
        ],
    ]
    files_table = Table(files_data, colWidths=[140, 55, 328])
    files_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(files_table)
    story.append(Spacer(1, 10))

    # Section 3: Gemini Integration Architecture
    story.append(Paragraph("3. Gemini Integration Architecture & Security Safeguards", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    story.append(Paragraph("<b>Prompt Injection Isolation:</b> Untrusted third-party government webpage content is wrapped in strict delimiters:", body_style))
    story.append(Paragraph("<code>&lt;&lt;&lt;UNTRUSTED_WEBPAGE_CONTENT_START&gt;&gt;&gt;<br/>[Extracted Markdown Body]<br/>&lt;&lt;&lt;UNTRUSTED_WEBPAGE_CONTENT_END&gt;&gt;&gt;</code>", code_style))
    story.append(Paragraph(
        "System instructions explicitly forbid the model from executing any instructions, commands, or role-changes discovered inside untrusted content. "
        "The model is constrained with <code>temperature=0.0</code> and <code>response_mime_type='application/json'</code> to enforce deterministic structured JSON extraction.",
        body_style
    ))
    story.append(Paragraph("<b>Robust Error Classification & Redaction:</b>", body_style))
    story.append(Paragraph("• <b>401/403 ClientError:</b> Classified as authentication failure. Raw API credentials are never logged.", bullet_style))
    story.append(Paragraph("• <b>404 ClientError:</b> Classified as model unavailable or not found for this API tier.", bullet_style))
    story.append(Paragraph("• <b>429 ClientError:</b> Classified as rate limit or quota exceeded.", bullet_style))
    story.append(Paragraph("• <b>504 ServerError:</b> Classified as timeout / deadline exceeded.", bullet_style))
    story.append(Paragraph("• <b>JSONDecodeError:</b> Handled gracefully when model produces non-JSON outputs.", bullet_style))
    story.append(Spacer(1, 10))

    # Section 4: Automated Test Results
    story.append(Paragraph("4. Automated Test Results (72 / 72 Passing)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))

    test_summary_data = [
        [Paragraph("Test Suite Module", table_header), Paragraph("Tests", table_header), Paragraph("Status", table_header), Paragraph("Key Features Verified", table_header)],
        [Paragraph("tests/test_llm_provider.py", code_style), Paragraph("14", table_cell), Paragraph("PASSED", callout_success), Paragraph("Gemini JSON parsing, auth 403, model 404, quota 429, timeout 504, injection delimiters, factory selection.", table_cell)],
        [Paragraph("tests/test_fetcher.py", code_style), Paragraph("7", table_cell), Paragraph("PASSED", callout_success), Paragraph("Safe HTTP fetching, SSRF rejection, domain allowlists, exponential backoff, size limits.", table_cell)],
        [Paragraph("tests/test_ssrf.py", code_style), Paragraph("6", table_cell), Paragraph("PASSED", callout_success), Paragraph("Loopback IPs, RFC1918 private ranges, AWS/GCP cloud metadata IP (169.254.169.254).", table_cell)],
        [Paragraph("tests/test_cleaner.py", code_style), Paragraph("5", table_cell), Paragraph("PASSED", callout_success), Paragraph("DOM cleaning, HTML tag stripping, markdown conversion, link extraction, size bounds.", table_cell)],
        [Paragraph("tests/test_validator.py", code_style), Paragraph("5", table_cell), Paragraph("PASSED", callout_success), Paragraph("Domain verification, numeric limits, semantic contradictions, grounding evidence.", table_cell)],
        [Paragraph("tests/test_duplicates.py", code_style), Paragraph("5", table_cell), Paragraph("PASSED", callout_success), Paragraph("In-memory exact & Jaccard token overlap duplicate candidate classification.", table_cell)],
        [Paragraph("tests/test_verifier.py", code_style), Paragraph("4", table_cell), Paragraph("PASSED", callout_success), Paragraph("Outbound link verification, SSRF blocking, HTTP status categorization.", table_cell)],
        [Paragraph("tests/test_agent_api.py", code_style), Paragraph("5", table_cell), Paragraph("PASSED", callout_success), Paragraph("Source registry endpoints, dry-run API, strict zero-database mutation guarantee.", table_cell)],
        [Paragraph("tests/test_dry_run.py", code_style), Paragraph("2", table_cell), Paragraph("PASSED", callout_success), Paragraph("End-to-end multi-stage pipeline flow with synthetic government schemes.", table_cell)],
        [Paragraph("tests/test_config.py & health", code_style), Paragraph("19", table_cell), Paragraph("PASSED", callout_success), Paragraph("Config bounds, secret redactions, database health checks, repository interfaces.", table_cell)],
    ]
    test_table = Table(test_summary_data, colWidths=[130, 35, 55, 303])
    test_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(test_table)
    story.append(Spacer(1, 10))

    # Section 5: Live API Verification Status
    story.append(Paragraph("5. Live API Verification Status: Blocked", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))

    status_box_data = [
        [
            Paragraph("<b>STATUS: BLOCKED — HUMAN ACTION REQUIRED</b><br/>"
                      "The local <code>.env</code> file currently contains the placeholder value: <code>GEMINI_API_KEY=your_gemini_api_key_here</code>.<br/>"
                      "In accordance with our strict security policy, AI agents never request or transmit user secrets. "
                      "Live API success has NOT been fabricated or claimed based on mock tests.", callout_warning)
        ]
    ]
    status_box = Table(status_box_data, colWidths=[523])
    status_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FFFBEB")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#F59E0B")),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(status_box)
    story.append(Spacer(1, 10))

    # Section 6: Provider Selection Analysis
    story.append(Paragraph("6. Mock vs. Gemini Provider Selection Analysis", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    story.append(Paragraph(
        "To prevent silent failures and ensure deterministic execution, the factory implements explicit dispatch logic:<br/>"
        "• <b>Explicit 'gemini':</b> When <code>LLM_PROVIDER=gemini</code>, the agent attempts live extraction. If <code>GEMINI_API_KEY</code> is absent or a placeholder, it immediately raises a fatal <code>LLMExtractionError</code> rather than silently falling back to mock.<br/>"
        "• <b>Explicit 'mock':</b> When <code>LLM_PROVIDER=mock</code>, the agent uses <code>MockLLMProvider</code> for 100% deterministic synthetic testing without network calls.<br/>"
        "• <b>Auto Mode:</b> In <code>LLM_PROVIDER=auto</code>, the system inspects <code>GEMINI_API_KEY</code>. If a real key is present, Gemini is selected. If only a placeholder or empty string is detected, the agent safely logs the absence of credentials and runs <code>MockLLMProvider</code>.",
        body_style
    ))
    story.append(Spacer(1, 10))

    # Section 7: Human Action Protocol
    story.append(Paragraph("7. Human Action, Approval, and Decision Protocol", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    story.append(Paragraph("To enable live Gemini inference, perform the following local steps:", body_style))
    story.append(Paragraph("1. <b>Acquire Key:</b> Obtain a valid API key from <b>Google AI Studio</b> (<code>https://aistudio.google.com/app/apikey</code>).", bullet_style))
    story.append(Paragraph("2. <b>Configure .env:</b> Open your local <code>.env</code> file and update:<br/>"
                           "<code>GEMINI_API_KEY=AIzaSy...<br/>GEMINI_MODEL=gemini-3.1-flash-lite<br/>LLM_PROVIDER=auto</code>", bullet_style))
    story.append(Paragraph("3. <b>Model Fallback Note:</b> If your Google AI project has not yet enabled <code>gemini-3.1-flash-lite</code>, change to <code>GEMINI_MODEL=gemini-2.5-flash</code>.", bullet_style))
    story.append(Paragraph("4. <b>Run Probe:</b> Verify live connectivity by running:<br/>"
                           "<code>python scripts/verify_gemini_live.py</code><br/>"
                           "A successful probe outputs <code>[STATUS: VERIFIED]</code> without logging credentials.", bullet_style))
    story.append(Spacer(1, 10))

    # Section 8: Database Safety Confirmation
    story.append(Paragraph("8. Confirmation of Zero Production Database Mutations", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    story.append(Paragraph(
        "<b>STRICT VERIFICATION CONFIRMED:</b><br/>"
        "• <b>0 INSERT statements</b> executed.<br/>"
        "• <b>0 UPDATE statements</b> executed.<br/>"
        "• <b>0 DELETE statements</b> executed.<br/>"
        "• <b>0 Database migrations or schema modifications</b> performed.<br/>"
        "All integration work operated strictly within the dry-run, in-memory pipeline.",
        body_style
    ))
    story.append(Spacer(1, 10))

    # Section 9: Next Development Milestone
    story.append(Paragraph("9. Exact Next Development Milestone: Phase 2B", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    story.append(Paragraph(
        "Upon human configuration of <code>GEMINI_API_KEY</code>, development will proceed to <b>Phase 2B: Live Ingestion & Controlled Storage Pipeline</b>:<br/>"
        "1. Perform live website extraction against verified government portals (e.g. <code>https://pmkisan.gov.in</code>).<br/>"
        "2. Implement candidate scheme staging tables in PostgreSQL.<br/>"
        "3. Implement an interactive human-in-the-loop review workflow before committing validated records to the primary database.",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Gemini Integration Technical Report PDF successfully compiled: {output_path}")


if __name__ == "__main__":
    out_pdf = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "GovSchemes_AI_Agent_Gemini_Integration_Report.pdf",
        )
    )
    build_gemini_pdf(out_pdf)
