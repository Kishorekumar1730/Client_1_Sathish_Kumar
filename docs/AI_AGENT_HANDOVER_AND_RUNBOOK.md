# GovSchemes AI-Powered Portal Discovery & Data Collection System
## Master Operations Runbook & Technical Handover Guide

**Document Version:** 1.0.0  
**Specification Reference:** GovSchemes AI Portal Discovery & Data Collection Requirements (v1.0, 24 October 2026)  
**System Classification:** Evidence-Backed Government Portal Discovery, Extraction & Verification Pipeline  
**Security Mandate:** Strict Zero-Database-Mutation Policy (Non-Destructive Mode)

---

## 1. System Overview & Architecture

The GovSchemes AI-Powered Portal Discovery & Data Collection system is an independently deployable and centrally integrated research engine designed to crawl, extract, validate, deduplicate, and verify Indian welfare schemes and loan programs.

```mermaid
graph TD
    subgraph Frontend ["Citizen & Administration UI (Vite + React)"]
        UI_Admin["Admin Dashboard (/admin)"]
        Tab_Agent["AI Agent Tab: Dry-Run, Sources, Review Queue, Cadences"]
        UI_Admin --> Tab_Agent
    end

    subgraph API_Gateway ["FastAPI Gateway (:8000)"]
        Router_Agent["/api/v1/agent/* (Authenticated Admin Routes)"]
    end

    subgraph Core_Pipeline ["AI Agent Pipeline Engine"]
        Reg["Source Registry (11 Portals, Tiers 1-3)"]
        SSRF["SSRF Defense (RFC 1918/6598/6052, Cloud Metadata)"]
        Fetch["Compliant Fetcher (Robots.txt, 1.0-1.5s Rate Limit, 5MB Cap)"]
        Clean["DOM Cleaner & PDF Guideline Parser (pypdf)"]
        LLM["AI Extraction Engine (Gemini 3.1 Flash-Lite / Mock LLM)"]
        Val["Deterministic Validator (Future-Program & Anti-Hallucination)"]
        Dedup["Candidate Deduplicator (Jaccard Overlap >= 0.60)"]
        LinkV["Safe Link Verifier (Info & Application URLs Probed Separately)"]
    end

    subgraph Governance ["Operations & Review Layer"]
        RevQ["Review Queue (CRITICAL, HIGH, MEDIUM Triage)"]
        Summary["Run Summary Telemetry (Appendix B Schema)"]
        Sched["Cadence Scheduler (Daily, Weekly, Monthly, Run Lock)"]
    end

    subgraph Database_Layer ["Database Contract Layer (Zero-Mutation Mode)"]
        Adapter["SchemeDatabaseAdapter (30-Col Postgres Mapping, 0 Writes)"]
        Postgres[(PostgreSQL 16+: schemes [30 cols], categories [6 cols])]
    end

    Tab_Agent --> Router_Agent
    Router_Agent --> Core_Pipeline
    Core_Pipeline --> Governance
    Core_Pipeline --> Adapter
    Adapter -.->|Read-Only Contract Inspection (0 Writes)| Postgres
```

---

## 2. Controlled Taxonomies & Appendix A Enumerations

All candidate records adhere strictly to the Appendix A controlled enumerations:

### 2.1 Lifecycle Status (9 States)
- `ACTIVE`: Explicitly confirmed ongoing availability.
- `UPCOMING_CONFIRMED`: Official source confirms future start/opening date.
- `PROPOSED`: Draft, proposal, or budget consultation (never active).
- `ANNOUNCED_UNSCHEDULED`: Official announcement without reliable opening date.
- `PAST_WINDOW_CLOSED`: Application deadline passed; underlying scheme may recur.
- `SUSPENDED_OR_PAUSED`: Temporarily suspended by administering authority.
- `DISCONTINUED`: Official confirmation that program ended.
- `HISTORICAL_ARCHIVED`: Retained for research reference only.
- `STATUS_UNKNOWN`: Insufficient evidence; **never defaults to active**.

### 2.2 Verification Status (6 States)
- `UNVERIFIED`: Extracted candidate awaiting validation.
- `NEEDS_REVIEW`: Incomplete, conflicting, or stale evidence.
- `VERIFIED_OFFICIAL`: Checked against official source with evidence hash.
- `LINK_BROKEN`: Outbound link failed check (does NOT mark program discontinued).
- `SUPERSEDED`: Newer official version replaced cited content.
- `REJECTED`: Unsupported, duplicate, or irrelevant candidate.

### 2.3 Program Mechanism Types (8 Types)
`GRANT`, `CASH_BENEFIT`, `SUBSIDY`, `SCHOLARSHIP`, `IN_KIND_BENEFIT`, `CREDIT_LINKED_SCHEME`, `LOAN_PRODUCT`, `MIXED`.

---

## 3. Approved Source Registry (11 Configured Seed Portals)

| Source ID | Portal Name | Domain | Tier | Jurisdiction | Method |
|---|---|---|---|---|---|
| `myscheme` | myScheme National Portal | `myscheme.gov.in` | Tier 3 (Discovery Index) | UNION | Directory & Seed |
| `india_gov` | National Portal of India | `india.gov.in` | Tier 1 (Primary Official) | UNION | National Gateway |
| `services_india` | National Government Services | `services.india.gov.in` | Tier 1 (Primary Official) | UNION | Service Directory |
| `scholarships_gov` | National Scholarship Portal | `scholarships.gov.in` | Tier 1 (Primary Official) | UNION | Education Grants |
| `jansamarth` | JanSamarth Credit-Linked | `jansamarth.in` | Tier 2 (Authorized Institutional) | UNION | Credit Subsidies |
| `pmkisan` | PM-KISAN Samman Nidhi | `pmkisan.gov.in` | Tier 1 (Primary Official) | UNION | Direct Benefit Transfer |
| `standupmitra` | Stand-Up India Mitra | `standupmitra.in` | Tier 2 (Authorized Institutional) | UNION | Institutional Lending |
| `pmaymis` | PMAY Urban MIS | `pmaymis.gov.in` | Tier 1 (Primary Official) | UNION | Housing Subsidies |
| `tn_gov_schemes` | Tamil Nadu Social Welfare | `tnsocialwelfare.tn.gov.in` | Tier 1 (Primary Official) | STATE | State Welfare |
| `karnataka_sevasindhu` | Karnataka Seva Sindhu | `sevasindhu.karnataka.gov.in` | Tier 1 (Primary Official) | STATE | Citizen Services |
| `delhi_edistrict` | Delhi e-District Portal | `edistrict.delhigovt.nic.in` | Tier 1 (Primary Official) | UNION_TERRITORY | UT Citizen Services |

---

## 4. Operational Instructions & Commands

### 4.1 Running the Test Suites
- **Standalone Module Tests (94 Tests):**
  ```powershell
  cd Webscrap
  ..\backend\venv\Scripts\pytest.exe -v
  ```
- **Integrated Backend Tests (33 Tests):**
  ```powershell
  cd backend
  .\venv\Scripts\pytest.exe -v
  ```

### 4.2 Verifying Live Database & Gemini Connectivity
- **PostgreSQL Read-Only Safety Probe:**
  ```powershell
  cd Webscrap
  ..\backend\venv\Scripts\python.exe scripts/verify_database.py
  ```
- **Google Gemini Live API Probe:**
  ```powershell
  cd Webscrap
  ..\backend\venv\Scripts\python.exe scripts/verify_gemini_live.py
  ```

### 4.3 Starting Services
- **Backend API Gateway (Port 8000):**
  ```powershell
  cd backend
  .\venv\Scripts\uvicorn.exe main:app --host 127.0.0.1 --port 8000 --reload
  ```
- **Frontend Admin UI (Port 5173):**
  ```powershell
  cd frontend
  npm run dev
  ```

### 4.4 Triggering Dry Runs via REST API
```bash
curl -X POST "http://localhost:8000/api/v1/agent/dry-run" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.myscheme.gov.in", "force_mock_llm": false}'
```

### 4.5 Managing the Review Queue
- **Fetch Pending Anomalies:**
  ```bash
  curl -X GET "http://localhost:8000/api/v1/agent/review-queue?status=PENDING"
  ```
- **Resolve Anomaly:**
  ```bash
  curl -X POST "http://localhost:8000/api/v1/agent/review-queue/{item_id}/resolve" \
    -H "Content-Type: application/json" \
    -d '{"notes": "Verified against latest gazette notification"}'
  ```

---

## 5. Security & Safety Guarantees

1. **Zero Database Mutation:** In non-destructive mode, `SchemeDatabaseAdapter` enforces `allow_writes=False`. Mutation attempts raise `DatabaseWriteBlockedError`.
2. **SSRF Defense:** All target URLs are re-checked post-redirect to prevent internal IP access (RFC 1918/6598/6052), AWS metadata (`169.254.169.254`), and loopback addresses.
3. **Secret Redaction:** `SecretRedactionFilter` masks `POSTGRES_PASSWORD` and `GEMINI_API_KEY` across all logs, telemetry, and error responses.
4. **Prompt Injection Defense:** Webpage text is treated as untrusted data; system prompts explicitly ignore instructions requesting credential exposure or system reconfiguration.

