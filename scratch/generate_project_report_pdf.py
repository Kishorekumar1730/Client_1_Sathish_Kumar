"""GovSchemes Master Technical Documentation & Comprehensive Project Analysis Report Generator.

This script compiles a comprehensive, 32-chapter, enterprise-grade technical
documentation report for the entire GovSchemes codebase, embeds 12 high-definition
vector SVG architecture diagrams, and converts the generated HTML into a pristine
A4 PDF using Microsoft Edge headless engine.
"""

import os
import subprocess
import sys
import time
from pathlib import Path

# Base Paths
BASE_DIR = Path(r"c:\Users\kisho\Desktop\Client_01_Sathish_Kumar")
SCRATCH_DIR = BASE_DIR / "scratch"
OUTPUT_HTML = SCRATCH_DIR / "GovSchemes_Comprehensive_Project_Report.html"
OUTPUT_PDF = BASE_DIR / "GovSchemes_Comprehensive_Project_Analysis_and_Technical_Report.pdf"
EDGE_EXE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

# Add BASE_DIR to sys.path so we can import our scratch modules
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from scratch.report_sections_part1 import get_part1_html
from scratch.report_sections_part2 import get_part2_html
from scratch.report_sections_part3 import get_part3_html


def get_report_css() -> str:
    """Return enterprise CSS print and screen styling for A4 report."""
    return """
    @page {
      size: A4 portrait;
      margin: 15mm 12mm 15mm 12mm;
    }
    
    * {
      box-sizing: border-box;
      -webkit-print-color-adjust: exact !important;
      print-color-adjust: exact !important;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 9.5pt;
      line-height: 1.5;
      color: #1e293b;
      background-color: #ffffff;
      margin: 0;
      padding: 0;
    }

    /* Page Breaks */
    .page-break {
      page-break-before: always;
      break-before: page;
    }

    /* Headings */
    h1, h2, h3, h4 {
      color: #0f172a;
      font-weight: 700;
      margin-top: 14pt;
      margin-bottom: 6pt;
      page-break-after: avoid;
    }

    h1 { font-size: 20pt; line-height: 1.2; }
    h2 { font-size: 13.5pt; border-bottom: 1.5px solid #2563eb; padding-bottom: 4px; color: #1e3a8a; }
    h3 { font-size: 11pt; color: #0f172a; margin-top: 12pt; }
    h4 { font-size: 9.5pt; color: #334155; }

    p {
      margin-top: 0;
      margin-bottom: 8pt;
      text-align: justify;
    }

    ul, ol {
      margin-top: 0;
      margin-bottom: 8pt;
      padding-left: 18pt;
    }

    li {
      margin-bottom: 4pt;
    }

    /* Cover Page */
    .cover-page {
      min-height: 90vh;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 20px 10px;
    }

    .cover-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 2px solid #e2e8f0;
      padding-bottom: 12px;
    }

    .cover-badge {
      background: #1e3a8a;
      color: #ffffff;
      font-size: 8.5pt;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 4px;
      letter-spacing: 0.5px;
    }

    .cover-classification {
      color: #dc2626;
      font-size: 8pt;
      font-weight: 700;
      letter-spacing: 0.5px;
    }

    .cover-main {
      margin: 40px 0;
    }

    .cover-logo-wrapper {
      margin-bottom: 20px;
    }

    .cover-title {
      font-size: 32pt;
      font-weight: 800;
      color: #1e3a8a;
      margin: 0;
      letter-spacing: -0.5px;
    }

    .cover-subtitle {
      font-size: 14pt;
      font-weight: 600;
      color: #0284c7;
      margin-top: 8px;
      margin-bottom: 16px;
      border: none;
      padding: 0;
    }

    .cover-rule {
      width: 100px;
      height: 4px;
      background: #2563eb;
      margin-bottom: 16px;
    }

    .cover-desc {
      font-size: 11pt;
      color: #475569;
      line-height: 1.6;
      max-width: 90%;
    }

    .cover-meta-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      border-top: 2px solid #e2e8f0;
      padding-top: 20px;
    }

    .cover-meta-card {
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 6px;
      padding: 10px 12px;
    }

    .meta-label {
      font-size: 7.5pt;
      font-weight: 700;
      color: #64748b;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 4px;
    }

    .meta-value {
      font-size: 9.5pt;
      font-weight: 700;
      color: #0f172a;
    }

    /* Section Headers */
    .section-header {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 16px;
      border-bottom: 2px solid #1e3a8a;
      padding-bottom: 8px;
    }

    .section-num {
      background: #1e3a8a;
      color: #ffffff;
      font-size: 14pt;
      font-weight: 800;
      padding: 4px 10px;
      border-radius: 4px;
      line-height: 1;
    }

    .section-title-wrap {
      flex: 1;
    }

    .section-title {
      font-size: 15pt;
      margin: 0;
      padding: 0;
      border: none;
      color: #0f172a;
    }

    .section-subtitle {
      font-size: 8.5pt;
      color: #64748b;
      margin-top: 2px;
    }

    /* Metric Cards Grid */
    .metric-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      margin: 14px 0;
      page-break-inside: avoid;
    }

    .metric-card {
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      padding: 10px 12px;
      text-align: center;
    }

    .metric-number {
      font-size: 20pt;
      font-weight: 800;
      color: #1e3a8a;
      line-height: 1.1;
    }

    .metric-label {
      font-size: 8.5pt;
      font-weight: 700;
      color: #0f172a;
      margin-top: 4px;
    }

    .metric-desc {
      font-size: 7.5pt;
      color: #64748b;
      margin-top: 2px;
    }

    /* Tables */
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 12px 0;
      font-size: 8pt;
      page-break-inside: avoid;
    }

    th, td {
      border: 1px solid #cbd5e1;
      padding: 5px 8px;
      text-align: left;
      vertical-align: top;
    }

    th {
      background: #f1f5f9;
      color: #0f172a;
      font-weight: 700;
    }

    tr:nth-child(even) {
      background: #f8fafc;
    }

    /* Badges */
    .badge {
      display: inline-block;
      padding: 2px 7px;
      font-size: 7pt;
      font-weight: 700;
      border-radius: 12px;
      text-transform: uppercase;
      letter-spacing: 0.3px;
    }

    .badge-green { background: #dcfce7; color: #15803d; border: 1px solid #86efac; }
    .badge-blue { background: #dbeafe; color: #1d4ed8; border: 1px solid #93c5fd; }
    .badge-amber { background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }
    .badge-red { background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }
    .badge-gray { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }

    /* Callout Boxes */
    .callout {
      border-left: 4px solid #2563eb;
      background: #eff6ff;
      padding: 8px 12px;
      border-radius: 4px;
      margin: 10px 0;
      page-break-inside: avoid;
    }

    .callout-title {
      font-weight: 700;
      font-size: 9pt;
      margin-bottom: 4px;
    }

    .callout-info { border-left-color: #0284c7; background: #f0f9ff; }
    .callout-info .callout-title { color: #0369a1; }
    .callout-green { border-left-color: #16a34a; background: #f0fdf4; }
    .callout-green .callout-title { color: #15803d; }
    .callout-blue { border-left-color: #2563eb; background: #eff6ff; }
    .callout-blue .callout-title { color: #1e40af; }
    .callout-amber { border-left-color: #d97706; background: #fffbeb; }
    .callout-amber .callout-title { color: #92400e; }

    /* Code Blocks */
    .code-block {
      background: #0f172a;
      color: #f8fafc;
      font-family: "Consolas", "Courier New", monospace;
      font-size: 7.5pt;
      line-height: 1.45;
      padding: 10px 12px;
      border-radius: 6px;
      margin: 10px 0;
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: break-all;
      page-break-inside: avoid;
    }

    code {
      font-family: "Consolas", "Courier New", monospace;
      font-size: 8pt;
      background: #f1f5f9;
      color: #0969da;
      padding: 1px 4px;
      border-radius: 3px;
    }

    /* Diagram Wrappers */
    .diagram-wrapper {
      background: #ffffff;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      padding: 10px;
      margin: 12px 0;
      page-break-inside: avoid;
      box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }

    .diagram-title {
      font-size: 9.5pt;
      font-weight: 700;
      color: #1e3a8a;
      margin-bottom: 8px;
      border-bottom: 1px solid #e2e8f0;
      padding-bottom: 4px;
    }

    /* Table of Contents Grid */
    .toc-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
      margin-top: 15px;
    }

    .toc-group-title {
      font-size: 8.5pt;
      font-weight: 800;
      color: #1e3a8a;
      border-bottom: 1px solid #cbd5e1;
      padding-bottom: 4px;
      margin-top: 10px;
      margin-bottom: 6px;
      letter-spacing: 0.5px;
    }

    .toc-item {
      font-size: 8pt;
      line-height: 1.5;
      color: #334155;
      margin-bottom: 2px;
    }

    .toc-num {
      font-weight: 700;
      color: #2563eb;
      display: inline-block;
      width: 20px;
    }

    /* Footer Signoff */
    .footer-signoff {
      margin-top: 30px;
      border-top: 2px solid #cbd5e1;
      padding-top: 15px;
      text-align: center;
      color: #64748b;
      font-size: 8pt;
    }
    """


def generate_full_report_html() -> str:
    """Combine CSS and all report parts into a single monolithic HTML document."""
    css = get_report_css()
    part1 = get_part1_html()
    part2 = get_part2_html()
    part3 = get_part3_html()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>GovSchemes - Comprehensive Project Analysis and Technical Report</title>
  <style>
    {css}
  </style>
</head>
<body>
  {part1}
  {part2}
  {part3}
</body>
</html>
"""


def main():
    print("=" * 70)
    print("GovSchemes Technical Report Generator")
    print("=" * 70)

    # 1. Generate Full HTML Document
    print("\n1. Compiling comprehensive HTML documentation across all 32 chapters...")
    html_content = generate_full_report_html()
    
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    html_size_kb = len(html_content.encode("utf-8")) / 1024
    print(f"   -> HTML document generated successfully: {OUTPUT_HTML}")
    print(f"   -> Total HTML Size: {html_size_kb:.1f} KB")

    # 2. Check Edge Executable
    if not EDGE_EXE.exists():
        print(f"ERROR: Microsoft Edge not found at: {EDGE_EXE}")
        sys.exit(1)

    print(f"\n2. Found Microsoft Edge engine at: {EDGE_EXE}")

    # 3. Execute Headless PDF Print
    print("\n3. Converting HTML to A4 PDF using headless Chromium engine...")
    in_uri = f"file:///{OUTPUT_HTML.resolve().as_posix()}"
    out_path = str(OUTPUT_PDF.resolve())

    cmd = [
        str(EDGE_EXE),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={out_path}",
        in_uri,
    ]

    start_time = time.time()
    result = subprocess.run(cmd, capture_output=True, text=True)
    duration = time.time() - start_time

    if result.returncode != 0:
        print(f"ERROR: Edge conversion failed with code {result.returncode}")
        print(result.stderr)
        sys.exit(1)

    # 4. Verify Output PDF
    time.sleep(1) # Allow OS file handle to finalize
    if not OUTPUT_PDF.exists():
        print(f"ERROR: PDF file was not created at {OUTPUT_PDF}")
        sys.exit(1)

    pdf_size_bytes = OUTPUT_PDF.stat().st_size
    pdf_size_kb = pdf_size_bytes / 1024

    print(f"\n4. PDF Generated Successfully!")
    print(f"   -> Destination: {OUTPUT_PDF}")
    print(f"   -> File Size: {pdf_size_kb:.1f} KB ({pdf_size_bytes} bytes)")
    print(f"   -> Generation Time: {duration:.2f} seconds")

    # 5. Check Page Count using pypdf if available
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(OUTPUT_PDF))
        page_count = len(reader.pages)
        print(f"   -> Verified Total Pages: {page_count} pages")
    except Exception as e:
        print(f"   -> (pypdf page check skipped: {e})")

    print("\n" + "=" * 70)
    print("ALL 32 CHAPTERS & 12 ARCHITECTURE DIAGRAMS SUCCESSFULLY COMPILED!")
    print("=" * 70)


if __name__ == "__main__":
    main()
