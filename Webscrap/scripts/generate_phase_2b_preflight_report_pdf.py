"""Generate high-quality Phase 2B Preflight Readiness Report PDF using ReportLab."""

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
            self.drawString(36, 810, "GovSchemes AI Agent — Phase 2B Preflight Readiness Report")
            self.drawRightString(559, 810, "Environmental & Pipeline Verification")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(36, 804, 559, 804)

        # Running Footer (all pages)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(36, 32, 559, 32)
        self.drawString(36, 22, "GovSchemes AI Agent • Phase 2B Preflight Deliverable • Strict Zero-DB Mutation Guarantee")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(559, 22, page_str)
        self.restoreState()


def build_preflight_pdf(output_path: str):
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
        textColor=colors.HexColor("#0284C7"),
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
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=12,
        spaceAfter=5,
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
        fontSize=7.5,
        leading=10,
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
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#166534"),
    )

    callout_warning = ParagraphStyle(
        "CalloutWarning",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#B45309"),
    )

    callout_danger = ParagraphStyle(
        "CalloutDanger",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#B91C1C"),
    )

    story = []

    # Title & Subtitle
    story.append(Paragraph("GovSchemes AI Agent — Phase 2B Preflight Report", title_style))
    story.append(Paragraph("Live Fetching, PostgreSQL Security Probe & Readiness Assessment", subtitle_style))

    # Metadata Card
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    meta_data = [
        [
            Paragraph("<b>Role:</b> Senior AI Backend Engineer", meta_style),
            Paragraph("<b>AI Engine:</b> gemini-3.1-flash-lite (Verified Live)", meta_style),
            Paragraph(f"<b>Date:</b> {now_str}", meta_style),
        ],
        [
            Paragraph("<b>Automated Tests:</b> 73 / 73 Passing (100%)", meta_bold),
            Paragraph("<b>DB Mutation:</b> 0 Writes (Strict Guarantee)", meta_bold),
            Paragraph("<b>PostgreSQL Status:</b> Blocked (Auth Required)", callout_danger),
        ],
    ]
    meta_table = Table(meta_data, colWidths=[175, 185, 163])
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

    # Section 1: Preflight Task Overview
    story.append(Paragraph("1. Preflight Task Status Overview", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))

    overview_data = [
        [Paragraph("Preflight Task", table_header), Paragraph("Status", table_header), Paragraph("Summary Findings & Engineering Diagnostic", table_header)],
        [
            Paragraph("Task 1: Live Web Fetching", table_header),
            Paragraph("VERIFIED", callout_success),
            Paragraph("Tested 8 government portals. Verified SSRF barriers, rate limiting, and HTML parsing. Discovered GoDaddy intermediate CA omission on pmkisan.gov.in and Akamai WAF bot block on india.gov.in. Confirmed full content extraction on scholarships.gov.in (HTTP 200, 110KB).", table_cell),
        ],
        [
            Paragraph("Task 2: PostgreSQL Access", table_header),
            Paragraph("BLOCKED", callout_danger),
            Paragraph("PostgreSQL server is running on localhost:5432, but connection was rejected with 'FATAL: password authentication failed for user postgres'. Zero credentials leaked; zero database mutations executed.", table_cell),
        ],
        [
            Paragraph("Task 3: Phase 2B Readiness", table_header),
            Paragraph("VERIFIED", callout_success),
            Paragraph("Facts vs. assumptions analyzed. Recommended candidate staging table architecture to protect production database. Explicit human action points documented.", table_cell),
        ],
    ]
    overview_table = Table(overview_data, colWidths=[120, 65, 338])
    overview_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(overview_table)
    story.append(Spacer(1, 10))

    # Section 2: Task 1 - Live Web Fetching
    story.append(Paragraph("2. Task 1: Live Web Fetching Verification & Diagnostics", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    story.append(Paragraph(
        "A live probe was conducted using <code>SafeWebpageFetcher</code> and <code>HTMLContentCleaner</code> across candidate government sources. "
        "The fetcher enforces SSRF checking (including RFC 6052 NAT64 mapping), domain allowlists, robots.txt directives, per-domain rate limits, and response boundaries.",
        body_style
    ))

    portal_data = [
        [Paragraph("Target Portal", table_header), Paragraph("Outcome Status", table_header), Paragraph("HTTP", table_header), Paragraph("Size", table_header), Paragraph("Diagnostic / Root Cause", table_header)],
        [
            Paragraph("myscheme.gov.in", code_style),
            Paragraph("SUCCESS", callout_success),
            Paragraph("200", table_cell),
            Paragraph("88.9 KB", table_cell),
            Paragraph("Cleanly fetched and parsed into 1,548 chars markdown body.", table_cell),
        ],
        [
            Paragraph("scholarships.gov.in", code_style),
            Paragraph("SUCCESS", callout_success),
            Paragraph("200", table_cell),
            Paragraph("110.1 KB", table_cell),
            Paragraph("Cleanly parsed (4,218 chars markdown). Extracted real PM YASASVI scheme content.", table_cell),
        ],
        [
            Paragraph("jansamarth.in", code_style),
            Paragraph("SUCCESS", callout_success),
            Paragraph("200", table_cell),
            Paragraph("56.9 KB", table_cell),
            Paragraph("Credit-linked schemes portal reachable and indexed.", table_cell),
        ],
        [
            Paragraph("standupmitra.in", code_style),
            Paragraph("SUCCESS", callout_success),
            Paragraph("200", table_cell),
            Paragraph("240.9 KB", table_cell),
            Paragraph("SC/ST/Women entrepreneurship loan portal cleanly fetched.", table_cell),
        ],
        [
            Paragraph("pmaymis.gov.in", code_style),
            Paragraph("SUCCESS", callout_success),
            Paragraph("200", table_cell),
            Paragraph("64.2 KB", table_cell),
            Paragraph("PMAY Urban housing portal reachable and verified.", table_cell),
        ],
        [
            Paragraph("pmkisan.gov.in", code_style),
            Paragraph("NETWORK_ERROR", callout_danger),
            Paragraph("None", table_cell),
            Paragraph("0 B", table_cell),
            Paragraph("TLS Failure: Server uses GoDaddy CA without sending intermediate certificate chain.", table_cell),
        ],
        [
            Paragraph("india.gov.in", code_style),
            Paragraph("FORBIDDEN", callout_warning),
            Paragraph("403", table_cell),
            Paragraph("0 B", table_cell),
            Paragraph("Server-side Akamai/NIC bot mitigation WAF blocking automated client header.", table_cell),
        ],
        [
            Paragraph("services.india.gov.in", code_style),
            Paragraph("SSRF_BLOCKED", callout_danger),
            Paragraph("None", table_cell),
            Paragraph("0 B", table_cell),
            Paragraph("DNS resolution failure (Errno 11001); safely caught before network dispatch.", table_cell),
        ],
    ]
    portal_table = Table(portal_data, colWidths=[95, 80, 25, 45, 278])
    portal_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(portal_table)
    story.append(Spacer(1, 10))

    # Section 3: Task 2 - PostgreSQL Security Probe
    story.append(Paragraph("3. Task 2: PostgreSQL Access Verification & Security Findings", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    story.append(Paragraph(
        "A safe, non-destructive database inspection probe was executed using <code>DatabaseHealthService</code> and <code>scripts/verify_database.py</code>. "
        "The probe attempts a <code>SELECT 1</code> liveness ping followed by read-only SQLAlchemy metadata inspection.",
        body_style
    ))

    db_box_data = [
        [
            Paragraph("<b>STATUS: BLOCKED — AUTHENTICATION FAILED</b><br/>"
                      "• <b>Connection Check:</b> Server is actively listening on <code>localhost:5432</code> (latency: 184.28 ms).<br/>"
                      "• <b>Error:</b> <code>FATAL: password authentication failed for user 'postgres'</code>.<br/>"
                      "• <b>Root Cause:</b> The password configured in local <code>.env</code> does not match the active PostgreSQL instance.<br/>"
                      "• <b>Safety Guarantee:</b> Zero database writes, zero schema modifications, zero credentials exposed.", callout_danger)
        ]
    ]
    db_box = Table(db_box_data, colWidths=[523])
    db_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FEF2F2")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#EF4444")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(db_box)
    story.append(Spacer(1, 10))

    # Section 4: Task 3 - Phase 2B Readiness Assessment
    story.append(Paragraph("4. Task 3: Phase 2B Readiness Assessment & Risk Audit", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))

    facts_data = [
        [Paragraph("Architectural Dimension", table_header), Paragraph("Verified Facts (Proven by Test & Probe)", table_header), Paragraph("Unverified Assumptions (Risks)", table_header)],
        [
            Paragraph("AI Extraction (Gemini)", table_header),
            Paragraph("Live API verified with gemini-3.1-flash-lite. JSON output, prompt injection delimiters, and key redaction 100% operational.", table_cell),
            Paragraph("Assumes volume won't hit rate limits during batch discovery runs.", table_cell),
        ],
        [
            Paragraph("Web Fetching", table_header),
            Paragraph("5 of 8 registered government portals fetch and parse cleanly into structured markdown. SSRF barriers verified.", table_cell),
            Paragraph("Assumes all government portals serve complete intermediate TLS chains and permit automated clients.", table_cell),
        ],
        [
            Paragraph("PostgreSQL Database", table_header),
            Paragraph("PostgreSQL service is active on port 5432. Safe health inspection service built and verified with test databases.", table_cell),
            Paragraph("Cannot inspect actual table columns or row counts until local .env password is authenticated.", table_cell),
        ],
        [
            Paragraph("Data Integrity", table_header),
            Paragraph("73 / 73 automated tests passing. Zero production mutations executed. Dry-run pipeline strictly write-inhibited.", table_cell),
            Paragraph("Direct writes to 'schemes' table could contaminate production data with unverified AI candidates.", table_cell),
        ],
    ]
    facts_table = Table(facts_data, colWidths=[110, 215, 198])
    facts_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(facts_table)
    story.append(Spacer(1, 10))

    # Section 5: Human Action Points & Approval Checkpoints
    story.append(Paragraph("5. Human Action & Approval Protocol for Phase 2B", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceAfter=6))
    story.append(Paragraph("<b>Required Human Action 1: Configure PostgreSQL Credentials</b>", body_style))
    story.append(Paragraph("1. Open your local <code>.env</code> file.", bullet_style))
    story.append(Paragraph("2. Set <code>POSTGRES_PASSWORD=your_actual_postgres_password</code>.", bullet_style))
    story.append(Paragraph("3. Run: <code>python scripts/verify_database.py</code> to confirm read-only schema alignment.", bullet_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>Required Human Approval 2: Candidate Staging Isolation</b>", body_style))
    story.append(Paragraph(
        "To guarantee zero accidental data corruption of existing schemes, Phase 2B proposes creating an isolated "
        "<code>candidate_schemes_staging</code> table. Schemes will only enter the primary <code>schemes</code> table after explicit administrative review. "
        "Do you approve this staging architecture?",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Phase 2B Preflight Technical Report PDF successfully compiled: {output_path}")


if __name__ == "__main__":
    out_pdf = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "GovSchemes_AI_Agent_Phase_2B_Preflight_Report.pdf",
        )
    )
    build_preflight_pdf(out_pdf)
