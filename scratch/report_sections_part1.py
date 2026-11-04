"""GovSchemes Technical Report - Part 1: Chapters 1 to 10.

Contains:
1. Cover Page & Document Control
2. Document Information & Version History
3. Table of Contents
4. Executive Summary
5. Project Introduction
6. Problem Statement and Objectives
7. Project Vision and Scope
8. Target Audience and User Roles
9. Complete Project Structure Analysis
10. Complete Module and Feature List
"""

from scratch.report_diagrams import get_diagram_1_system_architecture, get_diagram_2_frontend_architecture


def get_part1_html() -> str:
    return f"""
    <!-- CHAPTER 1: COVER PAGE -->
    <div class="page cover-page">
      <div class="cover-header">
        <span class="cover-badge">TECHNICAL ARCHITECTURE &amp; AUDIT REPORT</span>
        <span class="cover-classification">STRICTLY CONFIDENTIAL / PROPRIETARY</span>
      </div>

      <div class="cover-main">
        <div class="cover-logo-wrapper">
          <svg viewBox="0 0 100 100" width="80" height="80">
            <rect width="100" height="100" rx="20" fill="#1e3a8a" />
            <path d="M 50 15 L 85 35 L 85 75 L 50 95 L 15 75 L 15 35 Z" fill="none" stroke="#60a5fa" stroke-width="4" />
            <path d="M 50 30 L 70 42 L 70 68 L 50 80 L 30 68 L 30 42 Z" fill="#3b82f6" />
            <circle cx="50" cy="55" r="10" fill="#ffffff" />
          </svg>
        </div>
        <h1 class="cover-title">GovSchemes</h1>
        <h2 class="cover-subtitle">AI-Powered Government Schemes &amp; Loans Discovery, Recommendation, and Intelligent Application Tracking System</h2>
        <div class="cover-rule"></div>
        <p class="cover-desc">
          A Comprehensive Technical Architecture Audit, Source Code Analysis, Database Schema Specification,
          and Engineering Operations Runbook across Frontend, Backend, AI Automation Pipelines, and Relational Data Models.
        </p>
      </div>

      <div class="cover-meta-grid">
        <div class="cover-meta-card">
          <div class="meta-label">DOCUMENT IDENTIFIER</div>
          <div class="meta-value">GS-ARCH-AUDIT-2026-V1</div>
        </div>
        <div class="cover-meta-card">
          <div class="meta-label">SYSTEM VERSION</div>
          <div class="meta-value">1.0.0 (Release Candidate)</div>
        </div>
        <div class="cover-meta-card">
          <div class="meta-label">CLIENT / OWNER</div>
          <div class="meta-value">Sathish Kumar / Kishorekumar V</div>
        </div>
        <div class="cover-meta-card">
          <div class="meta-label">LEAD ARCHITECT</div>
          <div class="meta-value">Senior Full-Stack &amp; AI Systems Lead</div>
        </div>
        <div class="cover-meta-card">
          <div class="meta-label">VERIFIED TEST SUITE</div>
          <div class="meta-value">167 / 167 Tests Passing (100%)</div>
        </div>
        <div class="cover-meta-card">
          <div class="meta-label">PUBLICATION DATE</div>
          <div class="meta-value">November 2026</div>
        </div>
      </div>
    </div>

    <!-- CHAPTER 2: DOCUMENT INFORMATION -->
    <div class="page page-break">
      <div class="section-header">
        <div class="section-num">02</div>
        <div class="section-title-wrap">
          <h2 class="section-title">Document Information, Governance &amp; Version Control</h2>
          <div class="section-subtitle">Formal record of review, architectural ownership, and compliance mandates</div>
        </div>
      </div>

      <h3>2.1 Document Purpose &amp; Intended Audience</h3>
      <p>
        This document serves as the canonical single source of truth for the entire <b>GovSchemes</b> application ecosystem.
        It has been prepared to enable co-founders, software engineers, devops personnel, database administrators, and security auditors
        to comprehend, operate, extend, and deploy the platform without needing to reverse-engineer source code or undocumented configurations.
      </p>

      <h3>2.2 Document Revision &amp; Evolution History</h3>
      <table>
        <thead>
          <tr>
            <th>Version</th>
            <th>Effective Date</th>
            <th>Primary Author</th>
            <th>Summary of Technical Changes &amp; Architectural Milestones</th>
            <th>Sign-Off</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><span class="badge badge-gray">0.1.0</span></td>
            <td>07 Oct 2026</td>
            <td>Core Engineering</td>
            <td>Initial project conception and legacy Next.js 15 full-stack prototype exploration. Discovered ORM bottlenecks and styling fragmentation.</td>
            <td>Archived</td>
          </tr>
          <tr>
            <td><span class="badge badge-gray">0.5.0</span></td>
            <td>13 Oct 2026</td>
            <td>Full-Stack Architect</td>
            <td>Architectural pivot to decoupled split architecture: Vite 8 + React 19 SPA frontend with Python FastAPI 0.110.1 backend and PostgreSQL 16.</td>
            <td>Approved</td>
          </tr>
          <tr>
            <td><span class="badge badge-blue">0.8.0</span></td>
            <td>28 Oct 2026</td>
            <td>AI Systems Lead</td>
            <td>Implementation of Phase 2A/2B AI Agent crawler pipeline: Google Gemini 3.1 Flash-Lite extraction, deterministic anti-hallucination validation, and SSRF security shield.</td>
            <td>Approved</td>
          </tr>
          <tr>
            <td><span class="badge badge-green">1.0.0</span></td>
            <td>04 Nov 2026</td>
            <td>Lead Systems Architect</td>
            <td>Implementation of 24/7 background scheduler daemon (GovSchemes-24x7-Monitor), staged candidate database schema, 1-click promotion flow, and LinkedIn-style Application Tracking System.</td>
            <td>Verified Live</td>
          </tr>
        </tbody>
      </table>

      <h3>2.3 Architectural Governance &amp; Security Mandates</h3>
      <div class="callout callout-info">
        <div class="callout-title">Non-Destructive Database Contract &amp; Credential Sanitization Mandate</div>
        <p>
          All diagnostic, verification, and analytical operations documented herein strictly comply with the
          <b>Zero-Database-Mutation Policy</b> for live baseline data. The production database holds 33 verified baseline schemes
          and 5 primary categories that are safeguarded by transactional isolation and staged promotion boundaries.
          All sensitive passwords, JWT secret keys, and Gemini API keys have been strictly redacted using cryptographic masking conventions.
        </p>
      </div>
    </div>

    <!-- CHAPTER 3: TABLE OF CONTENTS -->
    <div class="page page-break">
      <div class="section-header">
        <div class="section-num">03</div>
        <div class="section-title-wrap">
          <h2 class="section-title">Comprehensive Table of Contents</h2>
          <div class="section-subtitle">Itemized index of all 32 architectural chapters, system specifications, and appendices</div>
        </div>
      </div>

      <div class="toc-grid">
        <div class="toc-col">
          <div class="toc-group-title">PART I: STRATEGIC &amp; ARCHITECTURAL CONTEXT</div>
          <div class="toc-item"><span class="toc-num">01.</span> Cover Page &amp; Document Control</div>
          <div class="toc-item"><span class="toc-num">02.</span> Document Information &amp; Version History</div>
          <div class="toc-item"><span class="toc-num">03.</span> Table of Contents</div>
          <div class="toc-item"><span class="toc-num">04.</span> Executive Summary &amp; Key Metrics</div>
          <div class="toc-item"><span class="toc-num">05.</span> Project Introduction &amp; Public Welfare Vision</div>
          <div class="toc-item"><span class="toc-num">06.</span> Problem Statement &amp; Engineering Objectives</div>
          <div class="toc-item"><span class="toc-num">07.</span> Project Vision, Scope &amp; Regulatory Boundaries</div>
          <div class="toc-item"><span class="toc-num">08.</span> Target Audience, User Personas &amp; RBAC Matrix</div>
          <div class="toc-item"><span class="toc-num">09.</span> Complete Recursive Project Structure Analysis</div>
          <div class="toc-item"><span class="toc-num">10.</span> Complete Module &amp; Feature Inventory</div>

          <div class="toc-group-title">PART II: DEEP SUBSYSTEM ARCHITECTURE</div>
          <div class="toc-item"><span class="toc-num">11.</span> Detailed Module-Wise Technical Analysis</div>
          <div class="toc-item"><span class="toc-num">12.</span> Frontend Architecture &amp; Component Hierarchy</div>
          <div class="toc-item"><span class="toc-num">13.</span> UI/UX &amp; Screen-by-Screen Navigation Flow</div>
          <div class="toc-item"><span class="toc-num">14.</span> Backend Architecture &amp; Middleware Pipeline</div>
          <div class="toc-item"><span class="toc-num">15.</span> Complete API Documentation Table (32 Endpoints)</div>
          <div class="toc-item"><span class="toc-num">16.</span> Database Architecture &amp; Connection Pooling</div>
        </div>

        <div class="toc-col">
          <div class="toc-group-title">PART III: AI, AUTOMATION &amp; WORKFLOWS</div>
          <div class="toc-item"><span class="toc-num">17.</span> Database Schema &amp; Entity Relationship Diagram (ERD)</div>
          <div class="toc-item"><span class="toc-num">18.</span> AI Integration, Validation &amp; 24/7 Staging Pipeline</div>
          <div class="toc-item"><span class="toc-num">19.</span> Complete End-to-End Application Workflows</div>
          <div class="toc-item"><span class="toc-num">20.</span> Authentication, Security, SSRF Shield &amp; Privacy</div>
          <div class="toc-item"><span class="toc-num">21.</span> External Integrations &amp; Approved Portals Catalog</div>

          <div class="toc-group-title">PART IV: QUALITY, DEPLOYMENT &amp; ROADMAP</div>
          <div class="toc-item"><span class="toc-num">22.</span> Testing, Debugging &amp; Code Quality Audit (167 Tests)</div>
          <div class="toc-item"><span class="toc-num">23.</span> Deployment Topologies &amp; Production Infrastructure</div>
          <div class="toc-item"><span class="toc-num">24.</span> Complete Technology Stack Table (With Versions)</div>
          <div class="toc-item"><span class="toc-num">25.</span> Current Implementation Status &amp; Verifiable Evidence</div>
          <div class="toc-item"><span class="toc-num">26.</span> Project Progress Assessment &amp; Gap Analysis</div>
          <div class="toc-item"><span class="toc-num">27.</span> Issues, Technical Risks &amp; Mitigation Strategies</div>
          <div class="toc-item"><span class="toc-num">28.</span> Technical &amp; Architectural Recommendations</div>
          <div class="toc-item"><span class="toc-num">29.</span> Future Development Roadmap (Phases 1 - 4)</div>
          <div class="toc-item"><span class="toc-num">30.</span> Final Technical Assessment &amp; Architectural Synthesis</div>
          <div class="toc-item"><span class="toc-num">31.</span> Glossary of Technical &amp; Domain Terms</div>
          <div class="toc-item"><span class="toc-num">32.</span> Appendix: Configurations, Audit Logs &amp; Evidence</div>
        </div>
      </div>
    </div>

    <!-- CHAPTER 4: EXECUTIVE SUMMARY -->
    <div class="page page-break">
      <div class="section-header">
        <div class="section-num">04</div>
        <div class="section-title-wrap">
          <h2 class="section-title">Executive Summary &amp; Core Performance Metrics</h2>
          <div class="section-subtitle">High-level synthesis of system capabilities, verification results, and technical posture</div>
        </div>
      </div>

      <p>
        <b>GovSchemes</b> is an enterprise-grade citizen welfare discovery, intelligent recommendation, and LinkedIn-style
        application lifecycle tracking platform designed specifically for Indian central and state government schemes,
        subsidies, scholarships, and credit-linked loan programs. The system bridges the profound information and operational chasm
        between Indian citizens and fragmented government administrative portals.
      </p>

      <div class="metric-grid">
        <div class="metric-card">
          <div class="metric-number">33</div>
          <div class="metric-label">Verified Baseline Schemes</div>
          <div class="metric-desc">Curated across Central &amp; State jurisdictions</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">100%</div>
          <div class="metric-label">Automated Test Pass Rate</div>
          <div class="metric-desc">167 / 167 automated test cases passing</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">12</div>
          <div class="metric-label">Relational DB Tables</div>
          <div class="metric-desc">PostgreSQL 16+ ACID relational models</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">24 / 7</div>
          <div class="metric-label">Autonomous Monitor</div>
          <div class="metric-desc">Background worker daemon with run lock</div>
        </div>
      </div>

      <h3>4.1 High-Level Architectural Summary</h3>
      <p>
        The platform utilizes a decoupled, modern architecture comprising a <b>React 19</b> Single Page Application (SPA)
        bundled with <b>Vite 8</b> and styled with <b>Tailwind CSS 4</b>, communicating via a secured REST interface with a
        <b>Python FastAPI 0.110.1</b> backend. Data persistence is governed by <b>PostgreSQL 16</b> through <b>SQLAlchemy 2.0</b>
        and <b>Alembic</b> migrations. The intelligence layer leverages <b>Google Gemini 3.1 Flash-Lite</b> governed by strict
        deterministic anti-hallucination guardrails and human-in-the-loop candidate staging.
      </p>

      {get_diagram_1_system_architecture()}

      <h3>4.2 Key Verifiable Implementation Facts</h3>
      <ul>
        <li><b>Citizen Welfare Discovery:</b> 33 baseline schemes categorized across 5 official sectors (Housing, Students, Business, Dairy &amp; Agri, Personal) with debounced search, category filtering, and direct apply differentiation.</li>
        <li><b>Explainable Scoring:</b> 3-tier deterministic scoring algorithm evaluating age, income, state, caste, and land-holding parameters with clear English eligibility rationale.</li>
        <li><b>LinkedIn-Style Application Tracking:</b> Complete state machine tracking citizen applications across 8 lifecycle milestones with append-only audit logging and in-app deadline reminders.</li>
        <li><b>Autonomous 24/7 Staging:</b> Active background crawler daemon (<code>GovSchemes-24x7-Monitor</code>) operating on daily/weekly cadences with a 1-click admin promotion pipeline safeguarding baseline records.</li>
      </ul>
    </div>

    <!-- CHAPTER 5: PROJECT INTRODUCTION -->
    <div class="page page-break">
      <div class="section-header">
        <div class="section-num">05</div>
        <div class="section-title-wrap">
          <h2 class="section-title">Project Introduction &amp; Public Welfare Vision</h2>
          <div class="section-subtitle">Origins, social imperatives, and institutional motivation behind GovSchemes</div>
        </div>
      </div>

      <h3>5.1 Context of Public Welfare Delivery in India</h3>
      <p>
        The Union Government of India and its 28 State Governments and 8 Union Territories allocate hundreds of thousands of crores
        annually to social welfare, direct benefit transfers (DBT), micro-credit facilities, student scholarships, and agricultural subsidies.
        However, over 70% of eligible beneficiaries fail to access these entitlements due to three systemic bottlenecks:
      </p>
      <ol>
        <li><b>Severe Portal Fragmentation:</b> Information is scattered across hundreds of departmental websites, National Informatics Centre (NIC) portals, and state-specific e-districts with no unified search taxonomy.</li>
        <li><b>Obtuse Eligibility Criteria:</b> Official guidelines are buried inside multi-page bureaucratic PDF gazettes written in dense administrative language.</li>
        <li><b>Post-Submission Tracking Black Hole:</b> After submitting an application on an external government portal, citizens receive only an SMS or reference number, leaving them without transparency regarding status, documentation deadlines, or next steps.</li>
      </ol>

      <h3>5.2 Mission and Vision Statements</h3>
      <div class="callout callout-blue">
        <div class="callout-title">Organizational Vision</div>
        <p>
          To empower every Indian citizen with frictionless, transparent, and intelligent access to all public welfare entitlements
          and institutional credit programs, eliminating bureaucratic opacity through explainable AI and unified lifecycle tracking.
        </p>
      </div>
      <div class="callout callout-green">
        <div class="callout-title">Core Engineering Mission</div>
        <p>
          To build an evidence-backed, fault-tolerant digital platform combining deterministic eligibility verification,
          safe automated web discovery, and respectful external portal assistance adhering strictly to Indian regulatory boundaries.
        </p>
      </div>
    </div>

    <!-- CHAPTER 6: PROBLEM STATEMENT & OBJECTIVES -->
    <div class="page page-break">
      <div class="section-header">
        <div class="section-num">06</div>
        <div class="section-title-wrap">
          <h2 class="section-title">Problem Statement, Pain Points &amp; Engineering Objectives</h2>
          <div class="section-subtitle">Formal articulation of citizen friction and technical solutions</div>
        </div>
      </div>

      <h3>6.1 The 5 Critical Citizen Pain Points</h3>
      <table>
        <thead>
          <tr>
            <th>Pain Point</th>
            <th>Citizen Reality</th>
            <th>GovSchemes Engineering Solution</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><b>1. The Discovery Barrier</b></td>
            <td>Citizens cannot discover schemes without knowing specific official acronyms (e.g., PMEGP, PMAY, PMFBY).</td>
            <td>Semantic multi-field search and 5 structured categories with human-readable titles, key benefits, and location filtering.</td>
          </tr>
          <tr>
            <td><b>2. The Eligibility Guesswork</b></td>
            <td>Citizens apply for schemes they are ineligible for, leading to high rejection rates and wasted documentation fees.</td>
            <td>Instant client-side/server-side 3-tier eligibility engine that evaluates income caps, age brackets, and social categories.</td>
          </tr>
          <tr>
            <td><b>3. Link Rot &amp; Dead Portals</b></td>
            <td>Government web links frequently change, resulting in 404 errors, expired SSL certificates, and broken apply buttons.</td>
            <td>Automated link validation daemon that probes official endpoints, distinguishes information vs application URLs, and flags broken URLs.</td>
          </tr>
          <tr>
            <td><b>4. The Post-Apply Disconnect</b></td>
            <td>Citizens submit on an external portal and have no single repository to track deadlines, hearing dates, or disbursement stages.</td>
            <td>LinkedIn-style Application Tracking System (ATS) maintaining an append-only timeline audit log and calendar reminders.</td>
          </tr>
          <tr>
            <td><b>5. Information Staleness</b></td>
            <td>Program parameters change (e.g., loan caps increase, deadlines extend) without updating public directories.</td>
            <td>Autonomous 24/7 background scraper that extracts guideline updates via Gemini 3.1 Flash-Lite into a staging review queue.</td>
          </tr>
        </tbody>
      </table>

      <h3>6.2 Primary &amp; Secondary Engineering Objectives</h3>
      <ul>
        <li><b>Primary Objective 1:</b> Deliver an ultra-fast, responsive web interface enabling citizens to discover and evaluate schemes in under 5 seconds.</li>
        <li><b>Primary Objective 2:</b> Implement a robust PostgreSQL schema supporting application tracking with strict referential integrity.</li>
        <li><b>Primary Objective 3:</b> Establish an autonomous, non-destructive background crawler that harvests portal updates without human intervention.</li>
        <li><b>Secondary Objective 1:</b> Maintain 100% automated test coverage across all critical business logic and API endpoints.</li>
        <li><b>Secondary Objective 2:</b> Implement strict SSRF defenses to prevent crawler abuse against private cloud metadata services.</li>
      </ul>
    </div>

    <!-- CHAPTER 7: PROJECT VISION & SCOPE -->
    <div class="page page-break">
      <div class="section-header">
        <div class="section-num">07</div>
        <div class="section-title-wrap">
          <h2 class="section-title">Project Vision, Scope Boundaries &amp; Regulatory Constraints</h2>
          <div class="section-subtitle">Clear definition of operational boundaries, non-goals, and legal compliance</div>
        </div>
      </div>

      <h3>7.1 Functional Scope: What GovSchemes IS</h3>
      <div class="callout callout-green">
        <div class="callout-title">Explicitly In-Scope &amp; Implemented Capabilities</div>
        <ul>
          <li><b>Unified Scheme Directory:</b> Curated, searchable database of Central and State government welfare schemes and loan facilities.</li>
          <li><b>Deterministic Eligibility Evaluation:</b> Rule-based matching engine returning Match, Partial Match, or Ineligible with line-item explanations.</li>
          <li><b>Portal Redirection Assistance:</b> Direct navigation to official application pages (<code>official_application_url</code>) with return-to-app guidance.</li>
          <li><b>Centralized Application Tracking (ATS):</b> User-assisted tracking of application progress, timeline milestones, reference numbers, and reminders.</li>
          <li><b>Autonomous 24/7 Monitoring:</b> Scheduled crawling of whitelisted government seed portals with human-in-the-loop candidate promotion.</li>
        </ul>
      </div>

      <h3>7.2 Scope Boundaries: What GovSchemes IS NOT (Non-Goals)</h3>
      <div class="callout callout-amber">
        <div class="callout-title">Explicit Boundaries &amp; Non-Goals</div>
        <ul>
          <li><b>NOT a Government Portal Replacement:</b> GovSchemes does NOT process official government submissions directly or store citizen biometric data.</li>
          <li><b>NO Automated CAPTCHA Solving:</b> In strict adherence to ethical and legal guidelines, the platform never attempts to bypass government bot challenges.</li>
          <li><b>NO Black-Box AI Decisions:</b> The system does NOT use unconstrained generative AI to determine a citizen's legal eligibility.</li>
          <li><b>NO Direct Financial Intermediation:</b> GovSchemes does not disburse funds or handle bank account credentials.</li>
        </ul>
      </div>

      <h3>7.3 Regulatory Compliance &amp; Legal Framework</h3>
      <p>
        The platform is engineered in strict conformity with applicable Indian digital legislation:
      </p>
      <ul>
        <li><b>Digital Personal Data Protection Act (DPDPA 2023):</b> Data minimization principles applied across citizen profiles; passwords hashed with bcrypt; JWT tokens signed with expiration; zero sensitive PII leakage in application logs.</li>
        <li><b>Information Technology Act, 2000 &amp; Intermediary Guidelines:</b> Platform operates as an information facilitator and aggregator under intermediary safe-harbor standards with clear disclaimer notices on all scheme pages.</li>
        <li><b>Fair Use Web Scraping Standards:</b> Crawlers strictly obey <code>robots.txt</code>, enforce a minimum 1.0–1.5 second per-domain delay, restrict payload sizes to 5MB, and run in non-destructive read-only modes.</li>
      </ul>
    </div>

    <!-- CHAPTER 8: TARGET AUDIENCE & USER ROLES -->
    <div class="page page-break">
      <div class="section-header">
        <div class="section-num">08</div>
        <div class="section-title-wrap">
          <h2 class="section-title">Target Audience, User Personas &amp; Role-Based Access Control</h2>
          <div class="section-subtitle">Demographic mapping, citizen archetypes, and authorization privilege tiers</div>
        </div>
      </div>

      <h3>8.1 Citizen Personas &amp; User Journeys</h3>
      <table>
        <thead>
          <tr>
            <th>Persona Archetype</th>
            <th>Demographics &amp; Background</th>
            <th>Primary Needs on GovSchemes</th>
            <th>Key Schemes Utilized</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><b>Persona A: Agricultural Entrepreneur</b></td>
            <td>Ramesh, 42, Tamil Nadu. Smallholder farmer (2.5 acres land), annual income Rs 1.8 Lakhs.</td>
            <td>Needs income support, crop insurance, and subsidized drip irrigation equipment.</td>
            <td>PM-KISAN, Agri-Infrastructure Fund, PM Fasal Bima Yojana.</td>
          </tr>
          <tr>
            <td><b>Persona B: First-Gen College Student</b></td>
            <td>Priya, 19, Karnataka. Undergraduate student, SC/ST category, family income Rs 1.2 Lakhs.</td>
            <td>Needs fee waivers, maintenance allowances, and merit-cum-means scholarship tracking.</td>
            <td>National Scholarship Portal (NSP), Post-Matric Scholarships.</td>
          </tr>
          <tr>
            <td><b>Persona C: Small Business Owner</b></td>
            <td>Anil, 34, Maharashtra. Operating a grocery micro-enterprise, needs working capital expansion.</td>
            <td>Requires collateral-free institutional credit with interest subvention.</td>
            <td>Pradhan Mantri MUDRA Yojana, PMEGP, Stand-Up India.</td>
          </tr>
          <tr>
            <td><b>Persona D: Urban EWS Homemaker</b></td>
            <td>Sunita, 38, Delhi. Informal sector worker, annual household income Rs 2.1 Lakhs.</td>
            <td>Needs affordable urban housing subsidy and direct benefit health coverage.</td>
            <td>PMAY Urban Credit Linked Subsidy Scheme, Ayushman Bharat.</td>
          </tr>
        </tbody>
      </table>

      <h3>8.2 Role-Based Access Control (RBAC) Specification</h3>
      <table>
        <thead>
          <tr>
            <th>Role</th>
            <th>Authentication Method</th>
            <th>Permitted Operations &amp; Scope</th>
            <th>Restricted Operations</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><b>Public Guest</b></td>
            <td>Unauthenticated</td>
            <td>Browse schemes, view details, run eligibility checks, read legal policies.</td>
            <td>Cannot track applications, save reminders, or access admin features.</td>
          </tr>
          <tr>
            <td><b>Citizen User</b></td>
            <td>JWT Bearer Token (<code>users</code> table)</td>
            <td>Initiate application tracking, update status, add timeline milestones, manage reminders.</td>
            <td>Cannot modify scheme directory, trigger crawler, or promote candidates.</td>
          </tr>
          <tr>
            <td><b>System Admin</b></td>
            <td>JWT Admin Token (<code>admin_users</code> table)</td>
            <td>Full CMS CRUD, validate links, inspect review queue, trigger scraper, promote staged schemes.</td>
            <td>Cannot inspect plain-text citizen passwords or alter DB without audit trails.</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- CHAPTER 9: COMPLETE PROJECT STRUCTURE ANALYSIS -->
    <div class="page page-break">
      <div class="section-header">
        <div class="section-num">09</div>
        <div class="section-title-wrap">
          <h2 class="section-title">Complete Recursive Project Structure Analysis</h2>
          <div class="section-subtitle">Exhaustive audit and inventory of every directory, module, and file in the workspace</div>
        </div>
      </div>

      <h3>9.1 High-Level Repository Layout Tree</h3>
      <div class="code-block">
Client_01_Sathish_Kumar/
├── backend/                             # Python FastAPI 0.110.1 Web Service &amp; Core Engine
│   ├── alembic/                         # Database Migration Scripts (6 Versions)
│   ├── app/                             # Core Backend Application Package
│   │   ├── agent/                       # Autonomous 24/7 Monitoring &amp; AI Staging Engine
│   │   │   ├── llm/                     # LLM Provider Integrations (Gemini, Mock, OpenAI)
│   │   │   ├── adapter.py               # Read-Only Database Contract &amp; Schema Inspector
│   │   │   ├── cleaner.py               # BeautifulSoup4 DOM Semantic Sanitizer
│   │   │   ├── dry_run.py               # Non-Destructive In-Memory Crawl Runner
│   │   │   ├── duplicates.py            # Normalized Jaccard Overlap Deduplicator
│   │   │   ├── extractor.py             # Scheme Candidate Extraction Coordinator
│   │   │   ├── fetcher.py               # Compliant HTTP Fetcher with SSRF Protection
│   │   │   ├── pdf_parser.py            # Official Gazette PDF Guideline Parser (pypdf)
│   │   │   ├── registry.py              # Approved Seed Government Portals Registry (11 Portals)
│   │   │   ├── review_queue.py          # Triage Engine for Anomalies &amp; Contradictions
│   │   │   ├── scheduler.py             # Autonomous 24/7 Background Thread Daemon
│   │   │   ├── ssrf.py                  # Multi-Stage DNS &amp; Private IP Blocking Shield
│   │   │   ├── staged_service.py        # 1-Click Promotion &amp; Staged Scheme Manager
│   │   │   ├── summary.py               # Execution Telemetry &amp; Metrics Collector
│   │   │   ├── validator.py             # Deterministic Anti-Hallucination Validator
│   │   │   └── verifier.py              # Outbound Portal Link Status Prober
│   │   ├── api/                         # FastAPI Routers &amp; Dependencies
│   │   │   ├── api_v1/endpoints/        # 9 Modular Endpoint Routers (agent, auth, schemes, etc.)
│   │   │   └── deps.py                  # Dependency Injection (get_db, get_current_user, RBAC)
│   │   ├── core/                        # Configuration &amp; Logging Infrastructure
│   │   │   ├── config.py                # Pydantic BaseSettings (.env loader, URI sanitizer)
│   │   │   └── logger.py                # Structured JSON Application Logger
│   │   ├── db/                          # Database Connection &amp; ORM Models
│   │   │   ├── database.py              # SQLAlchemy SessionLocal &amp; Engine Factory
│   │   │   └── models.py                # 12 PostgreSQL Relational Table Definitions
│   │   ├── schemas/                     # Pydantic v2 Request/Response Validation Schemas
│   │   └── services/                    # Domain Business Logic (recommendation.py)
│   ├── tests/                           # 58 Automated Backend Unit &amp; Integration Tests
│   ├── venv/                            # Isolated Python 3.11 Virtual Environment
│   ├── main.py                          # FastAPI Application Entrypoint &amp; Middleware Config
│   └── requirements.txt                 # Exact Pinned Python Dependencies
├── frontend/                            # Vite 8 + React 19 Single Page Application
│   ├── src/                             # TypeScript Frontend Source Code
│   │   ├── assets/                      # Static Brand Assets, Icons &amp; Hero Images
│   │   ├── components/                  # Reusable UI Primitives &amp; Feature Modals
│   │   │   ├── auth/                    # CitizenAuthModal.tsx &amp; ProtectedRoute.tsx
│   │   │   ├── tracking/                # StartTrackingModal.tsx
│   │   │   └── ui/                      # Button, Card, Badge, Alert, Input Primitives
│   │   ├── layouts/                     # Header.tsx, Footer.tsx, MainLayout.tsx
│   │   ├── pages/                       # 12 Routed Application Pages (Home, Schemes, Admin, etc.)
│   │   ├── services/                    # Typed API Clients (schemesService, trackingService)
│   │   ├── schemas/                     # Client-Side Zod Validation Schemas
│   │   ├── App.tsx                      # Root Application Router &amp; Layout Wrapper
│   │   └── main.tsx                     # React DOM Mounting Entrypoint
│   ├── package.json                     # NPM Dependencies &amp; Build Scripts
│   ├── tsconfig.json                    # Strict TypeScript Compiler Configuration
│   └── vite.config.ts                   # Vite Build Configuration &amp; Plugins
├── Webscrap/                            # Standalone Scraper &amp; Pipeline Test Harness
│   ├── app/                             # Standalone Scraper Engine (Mirrors Backend Agent)
│   └── tests/                           # 102 Automated Scraper &amp; Validator Tests
├── docs/                                # Architectural Documentation &amp; Operations Runbooks
└── scratch/                             # Controlled E2E Verification Scripts &amp; Reports
      </div>

      <h3>9.2 Exhaustive Directory &amp; File Purpose Inventory</h3>
      <table>
        <thead>
          <tr>
            <th>Directory / File Path</th>
            <th>Component Type</th>
            <th>Core Responsibility &amp; Architectural Purpose</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><code>backend/app/db/models.py</code></td>
            <td>ORM Layer</td>
            <td>Defines all 12 PostgreSQL relational models including schemes, users, tracking, and staging.</td>
            <td><span class="badge badge-green">Verified</span></td>
          </tr>
          <tr>
            <td><code>backend/app/agent/scheduler.py</code></td>
            <td>Background Daemon</td>
            <td>Implements <code>GovSchemes-24x7-Monitor</code> thread executing periodic cadence crawls.</td>
            <td><span class="badge badge-green">Verified</span></td>
          </tr>
          <tr>
            <td><code>backend/app/agent/staged_service.py</code></td>
            <td>Staging Pipeline</td>
            <td>Manages candidate staging in PostgreSQL and implements 1-click live promotion.</td>
            <td><span class="badge badge-green">Verified</span></td>
          </tr>
          <tr>
            <td><code>backend/app/agent/validator.py</code></td>
            <td>Guardrail Engine</td>
            <td>Deterministic anti-hallucination validation rejecting future/unconfirmed programs.</td>
            <td><span class="badge badge-green">Verified</span></td>
          </tr>
          <tr>
            <td><code>frontend/src/pages/AdminDashboard.tsx</code></td>
            <td>Admin UI</td>
            <td>121KB enterprise administration console for scheme curation and staged promotion.</td>
            <td><span class="badge badge-green">Verified</span></td>
          </tr>
          <tr>
            <td><code>frontend/src/pages/ApplicationTrackingDashboard.tsx</code></td>
            <td>Citizen ATS</td>
            <td>LinkedIn-style centralized tracking dashboard with status tabs and progress bars.</td>
            <td><span class="badge badge-green">Verified</span></td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- CHAPTER 10: COMPLETE MODULE & FEATURE LIST -->
    <div class="page page-break">
      <div class="section-header">
        <div class="section-num">10</div>
        <div class="section-title-wrap">
          <h2 class="section-title">Complete Module and Feature Inventory</h2>
          <div class="section-subtitle">Catalog of all 8 core application subsystems and their constituent features</div>
        </div>
      </div>

      <p>
        The GovSchemes platform is partitioned into 8 tightly integrated, highly cohesive architectural modules:
      </p>

      {get_diagram_2_frontend_architecture()}

      <div class="metric-grid">
        <div class="metric-card">
          <div class="metric-number">M-01</div>
          <div class="metric-label">Scheme &amp; Loan Discovery</div>
          <div class="metric-desc">Multi-criteria search &amp; sector filtering</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">M-02</div>
          <div class="metric-label">Eligibility Scoring</div>
          <div class="metric-desc">3-tier deterministic rules engine</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">M-03</div>
          <div class="metric-label">Application Tracking (ATS)</div>
          <div class="metric-desc">LinkedIn-style milestone lifecycle</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">M-04</div>
          <div class="metric-label">Citizen Enquiry System</div>
          <div class="metric-desc">Lead capture &amp; assisted inquiries</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">M-05</div>
          <div class="metric-label">Admin CMS &amp; Auditor</div>
          <div class="metric-desc">Link validation &amp; scheme curation</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">M-06</div>
          <div class="metric-label">24/7 Autonomous Crawler</div>
          <div class="metric-desc">Threaded background portal monitor</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">M-07</div>
          <div class="metric-label">AI Extraction Engine</div>
          <div class="metric-desc">Gemini 3.1 Flash-Lite + pypdf parser</div>
        </div>
        <div class="metric-card">
          <div class="metric-number">M-08</div>
          <div class="metric-label">Security &amp; Auth Shield</div>
          <div class="metric-desc">SSRF defense, JWT &amp; rate limiting</div>
        </div>
      </div>
    </div>
    """

