"""High-Definition Vector SVG Architecture Diagrams for GovSchemes Technical Report.

Contains 12 comprehensive diagrams representing the actual implemented architecture:
1. Overall System Architecture
2. Frontend Architecture & Component Hierarchy
3. Backend Architecture & Middleware Pipeline
4. Database Entity Relationship Diagram (ERD - 12 Tables)
5. Frontend-to-Backend HTTP Request/Response Flow
6. Backend-to-Database Transaction & Pool Lifecycle
7. Authentication, Session & RBAC Flow
8. End-to-End Citizen User Journey Flowchart
9. AI Portal Discovery, Extraction & Staging Pipeline
10. Autonomous 24/7 Background Scheduler Execution Flow
11. External Government Portal Integration Architecture (Methods A-E)
12. Enterprise Production Deployment & Infrastructure Topology
"""

def get_diagram_1_system_architecture() -> str:
    """Diagram 1: Overall System Architecture."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 1.1: Overall System Architecture & High-Level Component Topology</div>
      <svg viewBox="0 0 960 480" width="100%" height="420" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="grad-fe" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#3b82f6" />
            <stop offset="100%" stop-color="#1d4ed8" />
          </linearGradient>
          <linearGradient id="grad-be" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#10b981" />
            <stop offset="100%" stop-color="#047857" />
          </linearGradient>
          <linearGradient id="grad-db" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#8b5cf6" />
            <stop offset="100%" stop-color="#6d28d9" />
          </linearGradient>
          <linearGradient id="grad-ai" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#f59e0b" />
            <stop offset="100%" stop-color="#d97706" />
          </linearGradient>
          <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
            <feDropShadow dx="2" dy="3" stdDeviation="3" flood-opacity="0.15" />
          </filter>
          <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569" />
          </marker>
        </defs>

        <!-- Client Layer -->
        <rect x="20" y="20" width="920" height="90" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5" />
        <text x="35" y="42" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="12" fill="#334155">CLIENT & PRESENTATION LAYER (Vite 8 + React 19 + TypeScript)</text>
        
        <rect x="40" y="52" width="160" height="46" rx="6" fill="url(#grad-fe)" filter="url(#shadow)" />
        <text x="120" y="73" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Citizen Discovery</text>
        <text x="120" y="87" font-family="Segoe UI, sans-serif" font-size="9" fill="#e0f2fe" text-anchor="middle">/schemes &amp; /loans</text>

        <rect x="220" y="52" width="160" height="46" rx="6" fill="url(#grad-fe)" filter="url(#shadow)" />
        <text x="300" y="73" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Eligibility Engine</text>
        <text x="300" y="87" font-family="Segoe UI, sans-serif" font-size="9" fill="#e0f2fe" text-anchor="middle">/recommendations</text>

        <rect x="400" y="52" width="160" height="46" rx="6" fill="url(#grad-fe)" filter="url(#shadow)" />
        <text x="480" y="73" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Application Tracker</text>
        <text x="480" y="87" font-family="Segoe UI, sans-serif" font-size="9" fill="#e0f2fe" text-anchor="middle">/track &amp; /track/:id</text>

        <rect x="580" y="52" width="160" height="46" rx="6" fill="url(#grad-fe)" filter="url(#shadow)" />
        <text x="660" y="73" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Enquiry Capture</text>
        <text x="660" y="87" font-family="Segoe UI, sans-serif" font-size="9" fill="#e0f2fe" text-anchor="middle">/enquiry</text>

        <rect x="760" y="52" width="160" height="46" rx="6" fill="#1e293b" filter="url(#shadow)" />
        <text x="840" y="73" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Admin Dashboard</text>
        <text x="840" y="87" font-family="Segoe UI, sans-serif" font-size="9" fill="#94a3b8" text-anchor="middle">/admin (CMS &amp; Staging)</text>

        <!-- Communication Arrow -->
        <line x1="480" y1="110" x2="480" y2="148" stroke="#475569" stroke-width="2" stroke-dasharray="4" marker-end="url(#arrow)" />
        <rect x="420" y="122" width="120" height="18" rx="3" fill="#ffffff" stroke="#cbd5e1" />
        <text x="480" y="134" font-family="Segoe UI, sans-serif" font-size="9" fill="#475569" text-anchor="middle">REST JSON / JWT Bearer</text>

        <!-- Gateway & Backend Layer -->
        <rect x="20" y="150" width="920" height="160" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5" />
        <text x="35" y="172" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="12" fill="#047857">BACKEND APPLICATION GATEWAY (FastAPI 0.110.1 + Python 3.11 + Uvicorn)</text>
        
        <rect x="40" y="184" width="260" height="34" rx="5" fill="#f1f5f9" stroke="#94a3b8" />
        <text x="170" y="205" font-family="Segoe UI, sans-serif" font-size="10" fill="#1e293b" text-anchor="middle">Security Middleware: SlowAPI, CORS, CSP, HSTS</text>

        <rect x="320" y="184" width="280" height="34" rx="5" fill="#f1f5f9" stroke="#94a3b8" />
        <text x="460" y="205" font-family="Segoe UI, sans-serif" font-size="10" fill="#1e293b" text-anchor="middle">Auth &amp; Session: JWT (HS256) + bcrypt Passlib</text>

        <rect x="620" y="184" width="300" height="34" rx="5" fill="#f1f5f9" stroke="#94a3b8" />
        <text x="770" y="205" font-family="Segoe UI, sans-serif" font-size="10" fill="#1e293b" text-anchor="middle">Validation: Pydantic v2.12 + SQLAlchemy 2.0</text>

        <!-- Subsystems inside Backend -->
        <rect x="40" y="230" width="160" height="66" rx="6" fill="url(#grad-be)" filter="url(#shadow)" />
        <text x="120" y="252" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Scheme Service</text>
        <text x="120" y="267" font-family="Segoe UI, sans-serif" font-size="9" fill="#d1fae5" text-anchor="middle">Search, Filters, CRUD</text>
        <text x="120" y="281" font-family="Segoe UI, sans-serif" font-size="9" fill="#d1fae5" text-anchor="middle">Link Prober / Auditor</text>

        <rect x="220" y="230" width="160" height="66" rx="6" fill="url(#grad-be)" filter="url(#shadow)" />
        <text x="300" y="252" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Scoring Engine</text>
        <text x="300" y="267" font-family="Segoe UI, sans-serif" font-size="9" fill="#d1fae5" text-anchor="middle">3-Tier Recommendation</text>
        <text x="300" y="281" font-family="Segoe UI, sans-serif" font-size="9" fill="#d1fae5" text-anchor="middle">Deterministic Criteria</text>

        <rect x="400" y="230" width="160" height="66" rx="6" fill="url(#grad-be)" filter="url(#shadow)" />
        <text x="480" y="252" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">ATS Tracking Engine</text>
        <text x="480" y="267" font-family="Segoe UI, sans-serif" font-size="9" fill="#d1fae5" text-anchor="middle">Timeline Milestone Log</text>
        <text x="480" y="281" font-family="Segoe UI, sans-serif" font-size="9" fill="#d1fae5" text-anchor="middle">Reminders &amp; Deadlines</text>

        <rect x="580" y="230" width="160" height="66" rx="6" fill="url(#grad-be)" filter="url(#shadow)" />
        <text x="660" y="252" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Staging &amp; Promotion</text>
        <text x="660" y="267" font-family="Segoe UI, sans-serif" font-size="9" fill="#d1fae5" text-anchor="middle">1-Click Live Promotion</text>
        <text x="660" y="281" font-family="Segoe UI, sans-serif" font-size="9" fill="#d1fae5" text-anchor="middle">Anomaly Review Queue</text>

        <rect x="760" y="230" width="160" height="66" rx="6" fill="#0f766e" filter="url(#shadow)" />
        <text x="840" y="252" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">24/7 Scheduler Daemon</text>
        <text x="840" y="267" font-family="Segoe UI, sans-serif" font-size="9" fill="#ccfbf1" text-anchor="middle">Threaded Monitor</text>
        <text x="840" y="281" font-family="Segoe UI, sans-serif" font-size="9" fill="#ccfbf1" text-anchor="middle">Mutual Exclusion Lock</text>

        <!-- Downward Connectors -->
        <line x1="280" y1="310" x2="280" y2="350" stroke="#475569" stroke-width="2" marker-end="url(#arrow)" />
        <line x1="720" y1="310" x2="720" y2="350" stroke="#475569" stroke-width="2" marker-end="url(#arrow)" />

        <!-- Storage & External Layer -->
        <rect x="20" y="352" width="450" height="110" rx="8" fill="#f5f3ff" stroke="#c4b5fd" stroke-width="1.5" />
        <text x="35" y="374" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="12" fill="#6d28d9">PERSISTENCE LAYER (PostgreSQL 16+ Engine)</text>
        <rect x="35" y="386" width="420" height="64" rx="6" fill="url(#grad-db)" filter="url(#shadow)" />
        <text x="245" y="407" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">12 Core Relational Tables &amp; Connection Pool</text>
        <text x="245" y="423" font-family="Segoe UI, sans-serif" font-size="9.5" fill="#ede9fe" text-anchor="middle">schemes (33) | categories (5) | users | admin_users | tracked_applications</text>
        <text x="245" y="438" font-family="Segoe UI, sans-serif" font-size="9" fill="#ede9fe" text-anchor="middle">timeline_events | reminders | staged_schemes | review_items | agent_run_history</text>

        <rect x="490" y="352" width="450" height="110" rx="8" fill="#fffbeb" stroke="#fde68a" stroke-width="1.5" />
        <text x="505" y="374" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="12" fill="#b45309">AI EXTRACTION &amp; EXTERNAL PORTAL NETWORK</text>
        <rect x="505" y="386" width="205" height="64" rx="6" fill="url(#grad-ai)" filter="url(#shadow)" />
        <text x="607" y="407" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">AI Agent (LLM Engine)</text>
        <text x="607" y="423" font-family="Segoe UI, sans-serif" font-size="9" fill="#fef3c7" text-anchor="middle">Gemini 3.1 Flash-Lite</text>
        <text x="607" y="438" font-family="Segoe UI, sans-serif" font-size="9" fill="#fef3c7" text-anchor="middle">Anti-Hallucination Validator</text>

        <rect x="720" y="386" width="205" height="64" rx="6" fill="#0284c7" filter="url(#shadow)" />
        <text x="822" y="407" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">11 Official Gov Portals</text>
        <text x="822" y="423" font-family="Segoe UI, sans-serif" font-size="9" fill="#e0f2fe" text-anchor="middle">myScheme, JanSamarth, NSP</text>
        <text x="822" y="438" font-family="Segoe UI, sans-serif" font-size="9" fill="#e0f2fe" text-anchor="middle">PM-KISAN, PMAY, State Portals</text>
      </svg>
    </div>
    """

def get_diagram_2_frontend_architecture() -> str:
    """Diagram 2: Frontend Architecture & Component Hierarchy."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 2.1: Frontend Component Hierarchy & State Propagation</div>
      <svg viewBox="0 0 960 400" width="100%" height="350" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="fe-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563eb" />
          </marker>
        </defs>

        <!-- Root Component -->
        <rect x="360" y="15" width="240" height="42" rx="6" fill="#1e3a8a" />
        <text x="480" y="34" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="12" fill="#ffffff" text-anchor="middle">App.tsx (Root Provider &amp; Router)</text>
        <text x="480" y="48" font-family="Segoe UI, sans-serif" font-size="9" fill="#bfdbfe" text-anchor="middle">BrowserRouter + MainLayout Wrapper</text>

        <!-- Downward Lines -->
        <line x1="480" y1="57" x2="160" y2="95" stroke="#94a3b8" stroke-width="1.5" />
        <line x1="480" y1="57" x2="480" y2="95" stroke="#94a3b8" stroke-width="1.5" />
        <line x1="480" y1="57" x2="800" y2="95" stroke="#94a3b8" stroke-width="1.5" />

        <!-- Layout Layer -->
        <rect x="60" y="95" width="200" height="40" rx="5" fill="#2563eb" />
        <text x="160" y="115" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Header.tsx &amp; Nav</text>
        <text x="160" y="127" font-family="Segoe UI, sans-serif" font-size="9" fill="#dbeafe" text-anchor="middle">Citizen Auth Modal Trigger</text>

        <rect x="380" y="95" width="200" height="40" rx="5" fill="#2563eb" />
        <text x="480" y="115" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">MainLayout &amp; Outlet</text>
        <text x="480" y="127" font-family="Segoe UI, sans-serif" font-size="9" fill="#dbeafe" text-anchor="middle">ScrollToTop &amp; Container</text>

        <rect x="700" y="95" width="200" height="40" rx="5" fill="#2563eb" />
        <text x="800" y="115" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">Footer.tsx</text>
        <text x="800" y="127" font-family="Segoe UI, sans-serif" font-size="9" fill="#dbeafe" text-anchor="middle">Official Portal Links &amp; Disclaimers</text>

        <!-- Pages Layer -->
        <rect x="20" y="160" width="920" height="110" rx="8" fill="#f1f5f9" stroke="#cbd5e1" />
        <text x="35" y="180" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#334155">ROUTED APPLICATION PAGES (Dynamic View Layer)</text>

        <rect x="35" y="192" width="135" height="66" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="102" y="212" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">BrowseSchemes</text>
        <text x="102" y="226" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Category Filters</text>
        <text x="102" y="239" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Debounced Search</text>

        <rect x="185" y="192" width="135" height="66" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="252" y="212" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">GovernmentLoans</text>
        <text x="252" y="226" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Credit Programs</text>
        <text x="252" y="239" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Direct Apply Badges</text>

        <rect x="335" y="192" width="135" height="66" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="402" y="212" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">EligibilityCheck</text>
        <text x="402" y="226" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">React Hook Form</text>
        <text x="402" y="239" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Zod Schema Rules</text>

        <rect x="485" y="192" width="135" height="66" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="552" y="212" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">AppTracking</text>
        <text x="552" y="226" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">ATS Dashboard</text>
        <text x="552" y="239" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Status Filter Tabs</text>

        <rect x="635" y="192" width="135" height="66" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="702" y="212" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">AppDetails</text>
        <text x="702" y="226" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Timeline Events</text>
        <text x="702" y="239" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Milestone Reminders</text>

        <rect x="785" y="192" width="140" height="66" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="855" y="212" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">AdminDashboard</text>
        <text x="855" y="226" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">121KB CMS Console</text>
        <text x="855" y="239" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">1-Click Staging Promo</text>

        <!-- Downward Connectors -->
        <line x1="480" y1="270" x2="480" y2="295" stroke="#2563eb" stroke-width="2" marker-end="url(#fe-arrow)" />

        <!-- Services Layer -->
        <rect x="20" y="300" width="920" height="85" rx="8" fill="#e0f2fe" stroke="#7dd3fc" />
        <text x="35" y="320" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#0369a1">API CLIENT &amp; TYPED SERVICE LAYER (Axios Interceptors + localStorage JWT)</text>
        
        <rect x="40" y="330" width="200" height="44" rx="5" fill="#ffffff" stroke="#38bdf8" />
        <text x="140" y="348" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0c4a6e" text-anchor="middle">schemesService.ts</text>
        <text x="140" y="362" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0284c7" text-anchor="middle">getSchemes, getLoans, dryRun</text>

        <rect x="260" y="330" width="200" height="44" rx="5" fill="#ffffff" stroke="#38bdf8" />
        <text x="360" y="348" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0c4a6e" text-anchor="middle">trackingService.ts</text>
        <text x="360" y="362" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0284c7" text-anchor="middle">initiateTracking, addTimeline</text>

        <rect x="480" y="330" width="200" height="44" rx="5" fill="#ffffff" stroke="#38bdf8" />
        <text x="580" y="348" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0c4a6e" text-anchor="middle">authService.ts</text>
        <text x="580" y="362" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0284c7" text-anchor="middle">login, register, tokenStorage</text>

        <rect x="700" y="330" width="225" height="44" rx="5" fill="#ffffff" stroke="#38bdf8" />
        <text x="812" y="348" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0c4a6e" text-anchor="middle">apiClient.ts (Axios Base)</text>
        <text x="812" y="362" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0284c7" text-anchor="middle">Bearer Auth Header + 401 Intercept</text>
      </svg>
    </div>
    """

def get_diagram_3_backend_architecture() -> str:
    """Diagram 3: Backend Architecture & Middleware Pipeline."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 3.1: FastAPI Gateway Lifecycle, Middleware &amp; Service Decomposition</div>
      <svg viewBox="0 0 960 400" width="100%" height="350" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="be-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#047857" />
          </marker>
        </defs>

        <!-- Inbound Request -->
        <rect x="20" y="20" width="140" height="50" rx="5" fill="#1e293b" />
        <text x="90" y="42" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#ffffff" text-anchor="middle">HTTP Inbound</text>
        <text x="90" y="56" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#94a3b8" text-anchor="middle">:8000 /api/v1/*</text>

        <line x1="160" y1="45" x2="200" y2="45" stroke="#047857" stroke-width="2" marker-end="url(#be-arrow)" />

        <!-- Middleware Chain -->
        <rect x="205" y="10" width="735" height="70" rx="8" fill="#f0fdf4" stroke="#86efac" />
        <text x="220" y="30" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#166534">MIDDLEWARE EXECUTION PIPELINE</text>
        
        <rect x="220" y="38" width="165" height="34" rx="4" fill="#ffffff" stroke="#22c55e" />
        <text x="302" y="54" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9" fill="#15803d" text-anchor="middle">1. SlowAPI Limiter</text>
        <text x="302" y="66" font-family="Segoe UI, sans-serif" font-size="8" fill="#166534" text-anchor="middle">100/min per IP</text>

        <rect x="395" y="38" width="165" height="34" rx="4" fill="#ffffff" stroke="#22c55e" />
        <text x="477" y="54" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9" fill="#15803d" text-anchor="middle">2. CORS Middleware</text>
        <text x="477" y="66" font-family="Segoe UI, sans-serif" font-size="8" fill="#166534" text-anchor="middle">Whitelist :5173 / :3000</text>

        <rect x="570" y="38" width="175" height="34" rx="4" fill="#ffffff" stroke="#22c55e" />
        <text x="657" y="54" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9" fill="#15803d" text-anchor="middle">3. Security Headers</text>
        <text x="657" y="66" font-family="Segoe UI, sans-serif" font-size="8" fill="#166534" text-anchor="middle">HSTS, CSP, nosniff, DENY</text>

        <rect x="755" y="38" width="175" height="34" rx="4" fill="#ffffff" stroke="#22c55e" />
        <text x="842" y="54" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9" fill="#15803d" text-anchor="middle">4. Global Exception</text>
        <text x="842" y="66" font-family="Segoe UI, sans-serif" font-size="8" fill="#166534" text-anchor="middle">SQLAlchemy / Validation</text>

        <!-- Down to Routers -->
        <line x1="570" y1="80" x2="570" y2="105" stroke="#047857" stroke-width="2" marker-end="url(#be-arrow)" />

        <!-- Router Layer -->
        <rect x="20" y="110" width="920" height="120" rx="8" fill="#f8fafc" stroke="#cbd5e1" />
        <text x="35" y="130" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#334155">FASTAPI ROUTER SUBSYSTEM (api_router in main.py)</text>

        <rect x="35" y="142" width="165" height="75" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="117" y="162" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">auth &amp; health</text>
        <text x="117" y="176" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">/auth/login, /register</text>
        <text x="117" y="189" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">/auth/admin-login</text>
        <text x="117" y="202" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">/health (DB Ping)</text>

        <rect x="215" y="142" width="165" height="75" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="297" y="162" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">schemes &amp; loans</text>
        <text x="297" y="176" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">GET /schemes (Filters)</text>
        <text x="297" y="189" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">POST /schemes (Admin)</text>
        <text x="297" y="202" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">validate-all-links</text>

        <rect x="395" y="142" width="165" height="75" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="477" y="162" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">recommendations</text>
        <text x="477" y="176" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">POST /recommendations</text>
        <text x="477" y="189" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">3-Tier Rule Scoring</text>
        <text x="477" y="202" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Deterministic Explain</text>

        <rect x="575" y="142" width="165" height="75" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="657" y="162" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">tracking &amp; enquiry</text>
        <text x="657" y="176" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">POST /tracking/initiate</text>
        <text x="657" y="189" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">POST /tracking/:id/timeline</text>
        <text x="657" y="202" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">POST /enquiries (Lead)</text>

        <rect x="755" y="142" width="170" height="75" rx="5" fill="#ffffff" stroke="#94a3b8" />
        <text x="840" y="162" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#0f172a" text-anchor="middle">agent &amp; scheduler</text>
        <text x="840" y="176" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">/crawl/dry-run</text>
        <text x="840" y="189" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">/staged-schemes/promote</text>
        <text x="840" y="202" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">/scheduler/worker/start</text>

        <!-- Down to Core Services -->
        <line x1="480" y1="230" x2="480" y2="255" stroke="#047857" stroke-width="2" marker-end="url(#be-arrow)" />

        <!-- Services Layer -->
        <rect x="20" y="260" width="920" height="120" rx="8" fill="#f0fdf4" stroke="#bbf7d0" />
        <text x="35" y="280" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#166534">DOMAIN SERVICES &amp; PERSISTENCE CONTRACT (SQLAlchemy 2.0 ORM)</text>

        <rect x="40" y="292" width="200" height="75" rx="5" fill="#ffffff" stroke="#4ade80" />
        <text x="140" y="312" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#14532d" text-anchor="middle">recommendation.py</text>
        <text x="140" y="327" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">Age, Income, Land Limits</text>
        <text x="140" y="340" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">Category &amp; State Filter</text>
        <text x="140" y="353" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">Calculates 0-100 Score</text>

        <rect x="260" y="292" width="200" height="75" rx="5" fill="#ffffff" stroke="#4ade80" />
        <text x="360" y="312" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#14532d" text-anchor="middle">staged_service.py</text>
        <text x="360" y="327" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">stage_candidate()</text>
        <text x="360" y="340" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">promote_to_live_scheme()</text>
        <text x="360" y="353" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">Preserves 33 Live Baseline</text>

        <rect x="480" y="292" width="200" height="75" rx="5" fill="#ffffff" stroke="#4ade80" />
        <text x="580" y="312" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#14532d" text-anchor="middle">scheduler.py (Threaded)</text>
        <text x="580" y="327" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">GovSchemes-24x7-Monitor</text>
        <text x="580" y="340" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">Thread.is_alive() status</text>
        <text x="580" y="353" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">Auto-Start Lifespan Hook</text>

        <rect x="700" y="292" width="225" height="75" rx="5" fill="#ffffff" stroke="#4ade80" />
        <text x="812" y="312" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#14532d" text-anchor="middle">deps.py (Dependencies)</text>
        <text x="812" y="327" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">get_db (Session Generator)</text>
        <text x="812" y="340" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">get_current_user (JWT)</text>
        <text x="812" y="353" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">get_current_admin (RBAC)</text>
      </svg>
    </div>
    """

def get_diagram_4_database_erd() -> str:
    """Diagram 4: Database Entity Relationship Diagram (ERD)."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 4.1: PostgreSQL 12-Table Relational Schema &amp; Key Constraints (ERD)</div>
      <svg viewBox="0 0 960 480" width="100%" height="420" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="erd-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#6d28d9" />
          </marker>
        </defs>

        <!-- categories table -->
        <rect x="30" y="20" width="180" height="120" rx="5" fill="#f5f3ff" stroke="#8b5cf6" stroke-width="1.5" />
        <rect x="30" y="20" width="180" height="24" rx="5" fill="#6d28d9" />
        <text x="120" y="36" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#ffffff" text-anchor="middle">categories (5 Rows)</text>
        <text x="38" y="58" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a"><b>id</b>: INTEGER [PK]</text>
        <text x="38" y="74" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">name: VARCHAR(100) [UQ]</text>
        <text x="38" y="90" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">description: TEXT</text>
        <text x="38" y="106" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">is_active: BOOLEAN</text>
        <text x="38" y="122" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">created_at / updated_at</text>

        <!-- Connector categories -> schemes -->
        <line x1="210" y1="80" x2="260" y2="80" stroke="#6d28d9" stroke-width="1.5" marker-end="url(#erd-arrow)" />
        <text x="235" y="73" font-family="Segoe UI, sans-serif" font-size="8" fill="#6d28d9">1 : N</text>

        <!-- schemes table -->
        <rect x="260" y="20" width="220" height="230" rx="5" fill="#f5f3ff" stroke="#8b5cf6" stroke-width="1.5" />
        <rect x="260" y="20" width="220" height="24" rx="5" fill="#6d28d9" />
        <text x="370" y="36" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#ffffff" text-anchor="middle">schemes (33 Baseline Rows)</text>
        <text x="268" y="58" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a"><b>id</b>: INTEGER [PK]</text>
        <text x="268" y="74" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">category_id: INT [FK -> categories.id]</text>
        <text x="268" y="90" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">title: VARCHAR(255) [IDX]</text>
        <text x="268" y="106" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">type: VARCHAR(50) (scheme/loan)</text>
        <text x="268" y="122" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">state_applicability: VARCHAR(100)</text>
        <text x="268" y="138" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">benefits / documents: JSON</text>
        <text x="268" y="154" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">eligibility_rules: JSONB</text>
        <text x="268" y="170" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">is_direct_apply: BOOLEAN</text>
        <text x="268" y="186" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">official_application_url: VARCHAR</text>
        <text x="268" y="202" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">official_information_url: VARCHAR</text>
        <text x="268" y="218" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">link_status: VARCHAR(50)</text>
        <text x="268" y="234" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">is_active: BOOLEAN [IDX]</text>

        <!-- users table -->
        <rect x="730" y="20" width="200" height="130" rx="5" fill="#f5f3ff" stroke="#8b5cf6" stroke-width="1.5" />
        <rect x="730" y="20" width="200" height="24" rx="5" fill="#6d28d9" />
        <text x="830" y="36" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#ffffff" text-anchor="middle">users (Citizen Accounts)</text>
        <text x="738" y="58" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a"><b>id</b>: INTEGER [PK]</text>
        <text x="738" y="74" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">email: VARCHAR(255) [UQ, IDX]</text>
        <text x="738" y="90" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">hashed_password: VARCHAR(255)</text>
        <text x="738" y="106" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">full_name / phone / state</text>
        <text x="738" y="122" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">is_active: BOOLEAN</text>
        <text x="738" y="138" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">created_at / updated_at</text>

        <!-- Connectors into tracked_applications -->
        <line x1="480" y1="120" x2="520" y2="120" stroke="#6d28d9" stroke-width="1.5" marker-end="url(#erd-arrow)" />
        <line x1="730" y1="100" x2="690" y2="100" stroke="#6d28d9" stroke-width="1.5" marker-end="url(#erd-arrow)" />

        <!-- tracked_applications table -->
        <rect x="510" y="70" width="190" height="180" rx="5" fill="#ede9fe" stroke="#7c3aed" stroke-width="1.5" />
        <rect x="510" y="70" width="190" height="24" rx="5" fill="#5b21b6" />
        <text x="605" y="86" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#ffffff" text-anchor="middle">tracked_applications (ATS)</text>
        <text x="518" y="108" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a"><b>id</b>: INTEGER [PK]</text>
        <text x="518" y="124" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">user_id: INT [FK -> users.id]</text>
        <text x="518" y="140" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">scheme_id: INT [FK -> schemes.id]</text>
        <text x="518" y="156" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">external_ref_no: VARCHAR(100)</text>
        <text x="518" y="172" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">status: VARCHAR(50) [IDX]</text>
        <text x="518" y="188" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">verification_level: VARCHAR(50)</text>
        <text x="518" y="204" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">tracking_method: VARCHAR(50)</text>
        <text x="518" y="220" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">user_notes / next_action</text>
        <text x="518" y="236" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f172a">initiated_at / updated_at</text>

        <!-- Downward to timeline and reminders -->
        <line x1="560" y1="250" x2="560" y2="290" stroke="#6d28d9" stroke-width="1.5" marker-end="url(#erd-arrow)" />
        <line x1="650" y1="250" x2="650" y2="290" stroke="#6d28d9" stroke-width="1.5" marker-end="url(#erd-arrow)" />

        <!-- application_timeline_events -->
        <rect x="470" y="290" width="200" height="130" rx="5" fill="#f5f3ff" stroke="#8b5cf6" stroke-width="1.5" />
        <rect x="470" y="290" width="200" height="24" rx="5" fill="#6d28d9" />
        <text x="570" y="306" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#ffffff" text-anchor="middle">timeline_events (Audit Log)</text>
        <text x="478" y="328" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a"><b>id</b>: INTEGER [PK]</text>
        <text x="478" y="342" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">application_id: INT [FK]</text>
        <text x="478" y="356" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">event_type: VARCHAR(100)</text>
        <text x="478" y="370" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">previous_status / new_status</text>
        <text x="478" y="384" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">source: USER/SYSTEM/AI</text>
        <text x="478" y="398" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">event_timestamp: DATETIME</text>
        <text x="478" y="412" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">notes / evidence_reference</text>

        <!-- application_reminders -->
        <rect x="690" y="290" width="180" height="130" rx="5" fill="#f5f3ff" stroke="#8b5cf6" stroke-width="1.5" />
        <rect x="690" y="290" width="180" height="24" rx="5" fill="#6d28d9" />
        <text x="780" y="306" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#ffffff" text-anchor="middle">application_reminders</text>
        <text x="698" y="328" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a"><b>id</b>: INTEGER [PK]</text>
        <text x="698" y="342" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">application_id: INT [FK]</text>
        <text x="698" y="356" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">action_type: DEADLINE/DOC</text>
        <text x="698" y="370" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">title: VARCHAR(255)</text>
        <text x="698" y="384" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">due_date: DATETIME</text>
        <text x="698" y="398" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">is_completed: BOOLEAN</text>
        <text x="698" y="412" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">reminder_channel: IN_APP</text>

        <!-- 24/7 Staging & Promotion Subsystem -->
        <rect x="30" y="290" width="200" height="170" rx="5" fill="#fef2f2" stroke="#f87171" stroke-width="1.5" />
        <rect x="30" y="290" width="200" height="24" rx="5" fill="#dc2626" />
        <text x="130" y="306" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#ffffff" text-anchor="middle">staged_schemes (AI Pipeline)</text>
        <text x="38" y="328" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a"><b>id</b>: INTEGER [PK]</text>
        <text x="38" y="342" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">run_id / source_id: VARCHAR</text>
        <text x="38" y="356" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">title / description / benefits</text>
        <text x="38" y="370" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">validation_status / score</text>
        <text x="38" y="384" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">link_status: VARCHAR(50)</text>
        <text x="38" y="398" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">ingestion_status: PENDING/PROMOTED</text>
        <text x="38" y="412" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">promoted_to_scheme_id: INT [FK]</text>
        <text x="38" y="426" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">created_at / reviewed_at</text>

        <!-- Promotion Arrow from staged to schemes -->
        <path d="M 130 290 L 130 220 L 255 220" fill="none" stroke="#dc2626" stroke-width="1.5" stroke-dasharray="3" marker-end="url(#erd-arrow)" />
        <text x="160" y="213" font-family="Segoe UI, sans-serif" font-size="8" fill="#dc2626">Promote to Live Scheme</text>

        <!-- review_queue_items and agent_run_history -->
        <rect x="250" y="290" width="200" height="150" rx="5" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.5" />
        <rect x="250" y="290" width="200" height="24" rx="5" fill="#d97706" />
        <text x="350" y="306" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#ffffff" text-anchor="middle">review_queue_items &amp; Telemetry</text>
        <text x="258" y="328" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a"><b>item_id</b>: VARCHAR [PK, UQ]</text>
        <text x="258" y="342" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">staged_scheme_id: INT [FK]</text>
        <text x="258" y="356" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">priority: CRITICAL/HIGH/MED</text>
        <text x="258" y="370" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">status: PENDING/RESOLVED</text>
        <text x="258" y="384" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a"><b>agent_run_history</b>: 7 Runs</text>
        <text x="258" y="398" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">run_id, trigger_type, duration_ms</text>
        <text x="258" y="412" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f172a">portals_crawled, staged_count</text>
      </svg>
    </div>
    """

def get_diagram_5_frontend_backend_flow() -> str:
    """Diagram 5: Frontend-to-Backend HTTP Request/Response Flow."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 5.1: Synchronous Frontend-to-Backend Request-Response Cycle</div>
      <svg viewBox="0 0 960 300" width="100%" height="260" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="flow-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#1e40af" />
          </marker>
        </defs>

        <!-- Columns -->
        <rect x="50" y="20" width="160" height="30" rx="4" fill="#3b82f6" />
        <text x="130" y="39" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">1. React View</text>

        <rect x="280" y="20" width="160" height="30" rx="4" fill="#0ea5e9" />
        <text x="360" y="39" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">2. Axios Client</text>

        <rect x="510" y="20" width="160" height="30" rx="4" fill="#10b981" />
        <text x="590" y="39" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">3. FastAPI Gateway</text>

        <rect x="740" y="20" width="160" height="30" rx="4" fill="#8b5cf6" />
        <text x="820" y="39" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#ffffff" text-anchor="middle">4. PostgreSQL / AI</text>

        <!-- Vertical Lifelines -->
        <line x1="130" y1="50" x2="130" y2="280" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="4" />
        <line x1="360" y1="50" x2="360" y2="280" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="4" />
        <line x1="590" y1="50" x2="590" y2="280" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="4" />
        <line x1="820" y1="50" x2="820" y2="280" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="4" />

        <!-- Sequence Step 1 -->
        <line x1="130" y1="80" x2="360" y2="80" stroke="#1e40af" stroke-width="1.5" marker-end="url(#flow-arrow)" />
        <text x="245" y="73" font-family="Segoe UI, sans-serif" font-size="9" fill="#1e40af" text-anchor="middle">User Action / Form Submit</text>

        <!-- Sequence Step 2 -->
        <line x1="360" y1="110" x2="590" y2="110" stroke="#1e40af" stroke-width="1.5" marker-end="url(#flow-arrow)" />
        <text x="475" y="103" font-family="Segoe UI, sans-serif" font-size="9" fill="#1e40af" text-anchor="middle">HTTP POST (Bearer Token Header)</text>

        <!-- Sequence Step 3 -->
        <line x1="590" y1="145" x2="820" y2="145" stroke="#1e40af" stroke-width="1.5" marker-end="url(#flow-arrow)" />
        <text x="705" y="138" font-family="Segoe UI, sans-serif" font-size="9" fill="#1e40af" text-anchor="middle">Pydantic Validate + SQL Query</text>

        <!-- Sequence Step 4 -->
        <line x1="820" y1="180" x2="590" y2="180" stroke="#059669" stroke-width="1.5" stroke-dasharray="3" marker-end="url(#flow-arrow)" />
        <text x="705" y="173" font-family="Segoe UI, sans-serif" font-size="9" fill="#059669" text-anchor="middle">DB Rows / Scored Candidates</text>

        <!-- Sequence Step 5 -->
        <line x1="590" y1="215" x2="360" y2="215" stroke="#059669" stroke-width="1.5" stroke-dasharray="3" marker-end="url(#flow-arrow)" />
        <text x="475" y="208" font-family="Segoe UI, sans-serif" font-size="9" fill="#059669" text-anchor="middle">HTTP 200 JSON Response</text>

        <!-- Sequence Step 6 -->
        <line x1="360" y1="245" x2="130" y2="245" stroke="#059669" stroke-width="1.5" stroke-dasharray="3" marker-end="url(#flow-arrow)" />
        <text x="245" y="238" font-family="Segoe UI, sans-serif" font-size="9" fill="#059669" text-anchor="middle">State Updated -> React Re-renders</text>
      </svg>
    </div>
    """

def get_diagram_6_backend_db_flow() -> str:
    """Diagram 6: Backend-to-Database Transaction & Connection Pool Lifecycle."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 6.1: SQLAlchemy 2.0 Connection Pooling &amp; Transaction Context Flow</div>
      <svg viewBox="0 0 960 280" width="100%" height="240" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="db-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#6d28d9" />
          </marker>
        </defs>

        <rect x="40" y="30" width="160" height="70" rx="6" fill="#f8fafc" stroke="#64748b" />
        <text x="120" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#0f172a" text-anchor="middle">FastAPI Request</text>
        <text x="120" y="70" font-family="Segoe UI, sans-serif" font-size="9" fill="#475569" text-anchor="middle">Depends(get_db)</text>
        <text x="120" y="85" font-family="Segoe UI, sans-serif" font-size="9" fill="#475569" text-anchor="middle">Yields SessionLocal()</text>

        <line x1="200" y1="65" x2="250" y2="65" stroke="#6d28d9" stroke-width="2" marker-end="url(#db-arrow)" />

        <rect x="255" y="30" width="180" height="70" rx="6" fill="#f5f3ff" stroke="#8b5cf6" />
        <text x="345" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#5b21b6" text-anchor="middle">QueuePool Check-Out</text>
        <text x="345" y="70" font-family="Segoe UI, sans-serif" font-size="9" fill="#6d28d9" text-anchor="middle">Pool Size: 5 persistent</text>
        <text x="345" y="85" font-family="Segoe UI, sans-serif" font-size="9" fill="#6d28d9" text-anchor="middle">Max Overflow: 5 conn</text>

        <line x1="435" y1="65" x2="485" y2="65" stroke="#6d28d9" stroke-width="2" marker-end="url(#db-arrow)" />

        <rect x="490" y="30" width="200" height="70" rx="6" fill="#ede9fe" stroke="#7c3aed" />
        <text x="590" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#4c1d95" text-anchor="middle">Transaction Execution</text>
        <text x="590" y="70" font-family="Segoe UI, sans-serif" font-size="9" fill="#5b21b6" text-anchor="middle">db.query() / db.add()</text>
        <text x="590" y="85" font-family="Segoe UI, sans-serif" font-size="9" fill="#5b21b6" text-anchor="middle">ACID Isolation</text>

        <line x1="690" y1="65" x2="740" y2="65" stroke="#6d28d9" stroke-width="2" marker-end="url(#db-arrow)" />

        <rect x="745" y="30" width="180" height="70" rx="6" fill="#fae8ff" stroke="#c026d3" />
        <text x="835" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#701a75" text-anchor="middle">PostgreSQL 16</text>
        <text x="835" y="70" font-family="Segoe UI, sans-serif" font-size="9" fill="#86198f" text-anchor="middle">Tables: schemes (33)</text>
        <text x="835" y="85" font-family="Segoe UI, sans-serif" font-size="9" fill="#86198f" text-anchor="middle">WAL Archiving</text>

        <!-- Return / Cleanup Flow -->
        <path d="M 835 100 L 835 150 L 590 150" fill="none" stroke="#059669" stroke-width="1.5" stroke-dasharray="3" marker-end="url(#db-arrow)" />
        <text x="710" y="142" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#059669">db.commit() / flush()</text>

        <path d="M 590 150 L 345 150" fill="none" stroke="#059669" stroke-width="1.5" stroke-dasharray="3" marker-end="url(#db-arrow)" />
        <text x="465" y="142" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#059669">db.close() in finally block</text>

        <path d="M 345 150 L 120 150 L 120 100" fill="none" stroke="#059669" stroke-width="1.5" stroke-dasharray="3" marker-end="url(#db-arrow)" />
        <text x="210" y="142" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#059669">Connection returned to pool</text>

        <!-- Rollback Handler Box -->
        <rect x="255" y="180" width="435" height="45" rx="5" fill="#fef2f2" stroke="#ef4444" stroke-width="1" />
        <text x="472" y="200" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#991b1b" text-anchor="middle">Automatic Exception Rollback Guarantee</text>
        <text x="472" y="215" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#b91c1c" text-anchor="middle">SQLAlchemyError handler intercepts runtime issues -> rolls back pending transaction -> prevents partial commits</text>
      </svg>
    </div>
    """

def get_diagram_7_auth_workflow() -> str:
    """Diagram 7: Authentication, Session & RBAC Flow."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 7.1: JWT Authentication, Stateless Session &amp; RBAC Authorization</div>
      <svg viewBox="0 0 960 290" width="100%" height="250" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="auth-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#1e3a8a" />
          </marker>
        </defs>

        <rect x="30" y="25" width="170" height="90" rx="6" fill="#eff6ff" stroke="#3b82f6" />
        <text x="115" y="48" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10.5" fill="#1e40af" text-anchor="middle">Citizen / Admin Login</text>
        <text x="115" y="65" font-family="Segoe UI, sans-serif" font-size="9" fill="#2563eb" text-anchor="middle">POST /api/v1/auth/login</text>
        <text x="115" y="80" font-family="Segoe UI, sans-serif" font-size="9" fill="#2563eb" text-anchor="middle">or /admin-login</text>
        <text x="115" y="95" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Payload: email, password</text>

        <line x1="200" y1="70" x2="250" y2="70" stroke="#1e3a8a" stroke-width="2" marker-end="url(#auth-arrow)" />

        <rect x="255" y="25" width="200" height="90" rx="6" fill="#f0fdf4" stroke="#22c55e" />
        <text x="355" y="48" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10.5" fill="#166534" text-anchor="middle">Password Hash Verification</text>
        <text x="355" y="65" font-family="Segoe UI, sans-serif" font-size="9" fill="#15803d" text-anchor="middle">Passlib bcrypt context</text>
        <text x="355" y="80" font-family="Segoe UI, sans-serif" font-size="9" fill="#15803d" text-anchor="middle">Query: users or admin_users</text>
        <text x="355" y="95" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Timing-safe comparison</text>

        <line x1="455" y1="70" x2="505" y2="70" stroke="#1e3a8a" stroke-width="2" marker-end="url(#auth-arrow)" />

        <rect x="510" y="25" width="200" height="90" rx="6" fill="#fdf4ff" stroke="#d946ef" />
        <text x="610" y="48" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10.5" fill="#86198f" text-anchor="middle">JWT Token Issuance</text>
        <text x="610" y="65" font-family="Segoe UI, sans-serif" font-size="9" fill="#a21caf" text-anchor="middle">python-jose (HS256)</text>
        <text x="610" y="80" font-family="Segoe UI, sans-serif" font-size="9" fill="#a21caf" text-anchor="middle">Claims: sub (email), exp (7d)</text>
        <text x="610" y="95" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Response: access_token, user</text>

        <line x1="710" y1="70" x2="760" y2="70" stroke="#1e3a8a" stroke-width="2" marker-end="url(#auth-arrow)" />

        <rect x="765" y="25" width="165" height="90" rx="6" fill="#fffbeb" stroke="#f59e0b" />
        <text x="847" y="48" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10.5" fill="#92400e" text-anchor="middle">Client Storage</text>
        <text x="847" y="65" font-family="Segoe UI, sans-serif" font-size="9" fill="#b45309" text-anchor="middle">localStorage.setItem()</text>
        <text x="847" y="80" font-family="Segoe UI, sans-serif" font-size="9" fill="#b45309" text-anchor="middle">'token' &amp; 'user'</text>
        <text x="847" y="95" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Header: Bearer &lt;jwt&gt;</text>

        <!-- Lower Box: Protected Request Inspection -->
        <rect x="30" y="145" width="900" height="110" rx="8" fill="#f8fafc" stroke="#94a3b8" />
        <text x="45" y="170" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#0f172a">PROTECTED ENDPOINT AUTHORIZATION PIPELINE (deps.py)</text>

        <rect x="50" y="185" width="250" height="55" rx="5" fill="#ffffff" stroke="#cbd5e1" />
        <text x="175" y="205" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#334155" text-anchor="middle">1. OAuth2PasswordBearer</text>
        <text x="175" y="222" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Extracts Authorization Header</text>

        <rect x="330" y="185" width="280" height="55" rx="5" fill="#ffffff" stroke="#cbd5e1" />
        <text x="470" y="205" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#334155" text-anchor="middle">2. get_current_user / get_current_admin</text>
        <text x="470" y="222" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Decodes Token + Validates Signature + Expiry</text>

        <rect x="640" y="185" width="270" height="55" rx="5" fill="#ffffff" stroke="#cbd5e1" />
        <text x="775" y="205" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#334155" text-anchor="middle">3. Role Enforcement &amp; Scope Access</text>
        <text x="775" y="222" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Admin routes raise 403 if user is non-admin</text>
      </svg>
    </div>
    """

def get_diagram_8_user_journey() -> str:
    """Diagram 8: Major User Journey Flowcharts."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 8.1: End-to-End Citizen Discovery, Recommendation &amp; Application Tracking Lifecycle</div>
      <svg viewBox="0 0 960 380" width="100%" height="330" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="uj-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#0284c7" />
          </marker>
        </defs>

        <!-- Phase 1: Landing -->
        <rect x="30" y="30" width="160" height="80" rx="6" fill="#e0f2fe" stroke="#38bdf8" />
        <text x="110" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#0369a1" text-anchor="middle">Phase 1: Discovery</text>
        <text x="110" y="73" font-family="Segoe UI, sans-serif" font-size="9" fill="#0284c7" text-anchor="middle">Landing on / or /schemes</text>
        <text x="110" y="88" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#075985" text-anchor="middle">Browse 33 verified programs</text>

        <line x1="190" y1="70" x2="240" y2="70" stroke="#0284c7" stroke-width="2" marker-end="url(#uj-arrow)" />

        <!-- Phase 2: Check Eligibility -->
        <rect x="245" y="30" width="170" height="80" rx="6" fill="#f0fdf4" stroke="#4ade80" />
        <text x="330" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#15803d" text-anchor="middle">Phase 2: Eligibility</text>
        <text x="330" y="73" font-family="Segoe UI, sans-serif" font-size="9" fill="#166534" text-anchor="middle">Input Age, Income, State</text>
        <text x="330" y="88" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#14532d" text-anchor="middle">Instant 3-Tier Match Score</text>

        <line x1="415" y1="70" x2="465" y2="70" stroke="#0284c7" stroke-width="2" marker-end="url(#uj-arrow)" />

        <!-- Phase 3: Selection -->
        <rect x="470" y="30" width="180" height="80" rx="6" fill="#fdf4ff" stroke="#e879f9" />
        <text x="560" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#a21caf" text-anchor="middle">Phase 3: Scheme Review</text>
        <text x="560" y="73" font-family="Segoe UI, sans-serif" font-size="9" fill="#86198f" text-anchor="middle">SchemeDetails Page</text>
        <text x="560" y="88" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#701a75" text-anchor="middle">Review Criteria &amp; Documents</text>

        <line x1="650" y1="70" x2="700" y2="70" stroke="#0284c7" stroke-width="2" marker-end="url(#uj-arrow)" />

        <!-- Phase 4: Track Modal -->
        <rect x="705" y="30" width="225" height="80" rx="6" fill="#fff7ed" stroke="#fb923c" />
        <text x="817" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#c2410c" text-anchor="middle">Phase 4: Initiate Tracking</text>
        <text x="817" y="73" font-family="Segoe UI, sans-serif" font-size="9" fill="#9a3412" text-anchor="middle">StartTrackingModal triggers</text>
        <text x="817" y="88" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#7c2d12" text-anchor="middle">Creates TrackedApplication Row</text>

        <!-- Downward into Application Portal Journey -->
        <path d="M 817 110 L 817 160 L 110 160 L 110 200" fill="none" stroke="#0284c7" stroke-width="2" marker-end="url(#uj-arrow)" />
        <text x="480" y="152" font-family="Segoe UI, sans-serif" font-size="9" fill="#0284c7" text-anchor="middle">Portal Redirection with Return Token &amp; External Guidance</text>

        <!-- Phase 5: Official Portal -->
        <rect x="30" y="205" width="180" height="90" rx="6" fill="#f1f5f9" stroke="#64748b" />
        <text x="120" y="230" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#0f172a" text-anchor="middle">Phase 5: Official Portal</text>
        <text x="120" y="248" font-family="Segoe UI, sans-serif" font-size="9" fill="#334155" text-anchor="middle">User completes KYC &amp; submit</text>
        <text x="120" y="263" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Receives Application Ref No.</text>
        <text x="120" y="278" font-family="Segoe UI, sans-serif" font-size="8" fill="#64748b" text-anchor="middle">(Method E / User-Assisted)</text>

        <line x1="210" y1="250" x2="260" y2="250" stroke="#0284c7" stroke-width="2" marker-end="url(#uj-arrow)" />

        <!-- Phase 6: Return to GovSchemes -->
        <rect x="265" y="205" width="190" height="90" rx="6" fill="#e0f2fe" stroke="#38bdf8" />
        <text x="360" y="230" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#0369a1" text-anchor="middle">Phase 6: Update Tracker</text>
        <text x="360" y="248" font-family="Segoe UI, sans-serif" font-size="9" fill="#0284c7" text-anchor="middle">User enters Ref No. &amp; Date</text>
        <text x="360" y="263" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#075985" text-anchor="middle">Status -> SUBMITTED</text>
        <text x="360" y="278" font-family="Segoe UI, sans-serif" font-size="8" fill="#0369a1" text-anchor="middle">Timeline Event Created</text>

        <line x1="455" y1="250" x2="505" y2="250" stroke="#0284c7" stroke-width="2" marker-end="url(#uj-arrow)" />

        <!-- Phase 7: Milestones & Deadlines -->
        <rect x="510" y="205" width="200" height="90" rx="6" fill="#fefce8" stroke="#eab308" />
        <text x="610" y="230" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#a16207" text-anchor="middle">Phase 7: Reminders &amp; ATS</text>
        <text x="610" y="248" font-family="Segoe UI, sans-serif" font-size="9" fill="#854d0e" text-anchor="middle">Set Document Due Dates</text>
        <text x="610" y="263" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#713f12" text-anchor="middle">In-App Notification Reminders</text>
        <text x="610" y="278" font-family="Segoe UI, sans-serif" font-size="8" fill="#a16207" text-anchor="middle">Review Application Timeline</text>

        <line x1="710" y1="250" x2="760" y2="250" stroke="#0284c7" stroke-width="2" marker-end="url(#uj-arrow)" />

        <!-- Phase 8: Final Resolution -->
        <rect x="765" y="205" width="165" height="90" rx="6" fill="#f0fdf4" stroke="#22c55e" />
        <text x="847" y="230" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#15803d" text-anchor="middle">Phase 8: Outcome</text>
        <text x="847" y="248" font-family="Segoe UI, sans-serif" font-size="9" fill="#166534" text-anchor="middle">APPROVED / DISBURSED</text>
        <text x="847" y="263" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#14532d" text-anchor="middle">Benefit Credited via DBT</text>
        <text x="847" y="278" font-family="Segoe UI, sans-serif" font-size="8" fill="#15803d" text-anchor="middle">Application Closed</text>

        <!-- Legend / Rule -->
        <text x="480" y="340" font-family="Segoe UI, sans-serif" font-size="9" fill="#64748b" text-anchor="middle">* Strict compliance note: GovSchemes assists navigation and tracks lifecycle; government agency processes the official submission.</text>
      </svg>
    </div>
    """

def get_diagram_9_ai_architecture() -> str:
    """Diagram 9: AI Processing & Candidate Staging Architecture."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 9.1: AI Agent Extraction, Anti-Hallucination &amp; Human-in-the-Loop Staging Pipeline</div>
      <svg viewBox="0 0 960 380" width="100%" height="330" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="ai-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#b45309" />
          </marker>
        </defs>

        <!-- Pipeline Flow Boxes -->
        <rect x="20" y="30" width="130" height="70" rx="5" fill="#fffbeb" stroke="#f59e0b" />
        <text x="85" y="52" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#92400e" text-anchor="middle">1. Source Registry</text>
        <text x="85" y="68" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#b45309" text-anchor="middle">11 Portals (Tiers 1-3)</text>
        <text x="85" y="82" font-family="Segoe UI, sans-serif" font-size="8" fill="#78350f" text-anchor="middle">myScheme, NSP, etc.</text>

        <line x1="150" y1="65" x2="175" y2="65" stroke="#b45309" stroke-width="1.5" marker-end="url(#ai-arrow)" />

        <rect x="180" y="30" width="130" height="70" rx="5" fill="#fffbeb" stroke="#f59e0b" />
        <text x="245" y="52" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#92400e" text-anchor="middle">2. SSRF Shield</text>
        <text x="245" y="68" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#b45309" text-anchor="middle">Blocks RFC 1918</text>
        <text x="245" y="82" font-family="Segoe UI, sans-serif" font-size="8" fill="#78350f" text-anchor="middle">Blocks 169.254 Metadata</text>

        <line x1="310" y1="65" x2="335" y2="65" stroke="#b45309" stroke-width="1.5" marker-end="url(#ai-arrow)" />

        <rect x="340" y="30" width="135" height="70" rx="5" fill="#fffbeb" stroke="#f59e0b" />
        <text x="407" y="52" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#92400e" text-anchor="middle">3. Compliant Fetch</text>
        <text x="407" y="68" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#b45309" text-anchor="middle">Robots.txt enforced</text>
        <text x="407" y="82" font-family="Segoe UI, sans-serif" font-size="8" fill="#78350f" text-anchor="middle">1.0-1.5s delay | 5MB Cap</text>

        <line x1="475" y1="65" x2="500" y2="65" stroke="#b45309" stroke-width="1.5" marker-end="url(#ai-arrow)" />

        <rect x="505" y="30" width="135" height="70" rx="5" fill="#fffbeb" stroke="#f59e0b" />
        <text x="572" y="52" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#92400e" text-anchor="middle">4. DOM/PDF Parse</text>
        <text x="572" y="68" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#b45309" text-anchor="middle">pypdf guideline parser</text>
        <text x="572" y="82" font-family="Segoe UI, sans-serif" font-size="8" fill="#78350f" text-anchor="middle">BS4 Semantic Cleaning</text>

        <line x1="640" y1="65" x2="665" y2="65" stroke="#b45309" stroke-width="1.5" marker-end="url(#ai-arrow)" />

        <rect x="670" y="30" width="135" height="70" rx="5" fill="#fffbeb" stroke="#f59e0b" />
        <text x="737" y="52" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#92400e" text-anchor="middle">5. Gemini LLM</text>
        <text x="737" y="68" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#b45309" text-anchor="middle">Gemini 3.1 Flash-Lite</text>
        <text x="737" y="82" font-family="Segoe UI, sans-serif" font-size="8" fill="#78350f" text-anchor="middle">Strict JSON Schema</text>

        <line x1="805" y1="65" x2="830" y2="65" stroke="#b45309" stroke-width="1.5" marker-end="url(#ai-arrow)" />

        <rect x="835" y="30" width="105" height="70" rx="5" fill="#fffbeb" stroke="#f59e0b" />
        <text x="887" y="52" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#92400e" text-anchor="middle">6. Candidate</text>
        <text x="887" y="68" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#b45309" text-anchor="middle">CandidateScheme</text>
        <text x="887" y="82" font-family="Segoe UI, sans-serif" font-size="8" fill="#78350f" text-anchor="middle">Pydantic Schema</text>

        <!-- Downward to Verification & Guardrails -->
        <path d="M 887 100 L 887 140 L 480 140 L 480 160" fill="none" stroke="#b45309" stroke-width="2" marker-end="url(#ai-arrow)" />
        <text x="680" y="132" font-family="Segoe UI, sans-serif" font-size="9" fill="#b45309" text-anchor="middle">Candidate Ingestion into Deterministic Guardrail Layer</text>

        <!-- Lower Guardrails Layer -->
        <rect x="20" y="165" width="920" height="95" rx="8" fill="#f8fafc" stroke="#94a3b8" />
        <text x="35" y="185" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#1e293b">DETERMINISTIC VALIDATION, DEDUPLICATION &amp; LINK VERIFICATION</text>

        <rect x="40" y="195" width="270" height="55" rx="5" fill="#ffffff" stroke="#cbd5e1" />
        <text x="175" y="215" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#0f172a" text-anchor="middle">A. Deterministic Validator</text>
        <text x="175" y="230" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Rejects future programs | Validates benefit words</text>
        <text x="175" y="242" font-family="Segoe UI, sans-serif" font-size="8" fill="#059669" text-anchor="middle">Produces validation_score (0.0 to 1.0)</text>

        <rect x="335" y="195" width="270" height="55" rx="5" fill="#ffffff" stroke="#cbd5e1" />
        <text x="470" y="215" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#0f172a" text-anchor="middle">B. Candidate Deduplicator</text>
        <text x="470" y="230" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Normalized Jaccard overlap (threshold >= 0.60)</text>
        <text x="470" y="242" font-family="Segoe UI, sans-serif" font-size="8" fill="#059669" text-anchor="middle">Prevents duplicate inserts into database</text>

        <rect x="630" y="195" width="295" height="55" rx="5" fill="#ffffff" stroke="#cbd5e1" />
        <text x="777" y="215" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#0f172a" text-anchor="middle">C. Safe Link Verifier</text>
        <text x="777" y="230" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Probes official_information_url &amp; application_url</text>
        <text x="777" y="242" font-family="Segoe UI, sans-serif" font-size="8" fill="#059669" text-anchor="middle">Sets verified / info_only / unverified</text>

        <!-- Down to Staging Table & Promotion -->
        <line x1="480" y1="260" x2="480" y2="285" stroke="#b45309" stroke-width="2" marker-end="url(#ai-arrow)" />

        <rect x="20" y="290" width="440" height="75" rx="6" fill="#fef2f2" stroke="#f87171" />
        <text x="240" y="312" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#991b1b" text-anchor="middle">staged_schemes Table (PostgreSQL)</text>
        <text x="240" y="328" font-family="Segoe UI, sans-serif" font-size="9" fill="#b91c1c" text-anchor="middle">Stores candidate with validation report &amp; link status</text>
        <text x="240" y="344" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#7f1d1d" text-anchor="middle">Status: PENDING_REVIEW (Live database remains untouched)</text>

        <!-- 1-Click Promotion Arrow -->
        <line x1="460" y1="327" x2="520" y2="327" stroke="#16a34a" stroke-width="2" marker-end="url(#ai-arrow)" />
        <text x="490" y="318" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="8" fill="#16a34a" text-anchor="middle">1-Click</text>

        <rect x="525" y="290" width="415" height="75" rx="6" fill="#f0fdf4" stroke="#86efac" />
        <text x="732" y="312" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#15803d" text-anchor="middle">schemes Table (Live Production DB)</text>
        <text x="732" y="328" font-family="Segoe UI, sans-serif" font-size="9" fill="#166534" text-anchor="middle">StagedSchemeService.promote_to_live_scheme()</text>
        <text x="732" y="344" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#14532d" text-anchor="middle">Candidate promoted to active scheme (33 -> 34+ schemes)</text>
      </svg>
    </div>
    """

def get_diagram_10_scheduler_workflow() -> str:
    """Diagram 10: Background Job and 24/7 Scheduler Workflow."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 10.1: Autonomous 24/7 Background Scheduler Execution &amp; Cadence Loop</div>
      <svg viewBox="0 0 960 300" width="100%" height="260" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="sched-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f766e" />
          </marker>
        </defs>

        <rect x="30" y="20" width="180" height="70" rx="6" fill="#f0fdfa" stroke="#14b8a6" />
        <text x="120" y="44" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10.5" fill="#0f766e" text-anchor="middle">Application Startup</text>
        <text x="120" y="60" font-family="Segoe UI, sans-serif" font-size="9" fill="#115e59" text-anchor="middle">FastAPI startup hook</text>
        <text x="120" y="74" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#134e4a" text-anchor="middle">SCHEDULER_AUTO_START</text>

        <line x1="210" y1="55" x2="260" y2="55" stroke="#0f766e" stroke-width="2" marker-end="url(#sched-arrow)" />

        <rect x="265" y="20" width="200" height="70" rx="6" fill="#ccfbf1" stroke="#2dd4bf" />
        <text x="365" y="44" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10.5" fill="#115e59" text-anchor="middle">Daemon Thread Launch</text>
        <text x="365" y="60" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f766e" text-anchor="middle">GovSchemes-24x7-Monitor</text>
        <text x="365" y="74" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#134e4a" text-anchor="middle">Poll interval: 60s</text>

        <line x1="465" y1="55" x2="515" y2="55" stroke="#0f766e" stroke-width="2" marker-end="url(#sched-arrow)" />

        <rect x="520" y="20" width="200" height="70" rx="6" fill="#99f6e4" stroke="#0d9488" />
        <text x="620" y="44" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10.5" fill="#134e4a" text-anchor="middle">Cadence Due Check</text>
        <text x="620" y="60" font-family="Segoe UI, sans-serif" font-size="9" fill="#115e59" text-anchor="middle">DAILY / WEEKLY / MONTHLY</text>
        <text x="620" y="74" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#0f766e" text-anchor="middle">Compares last_run_at</text>

        <line x1="720" y1="55" x2="770" y2="55" stroke="#0f766e" stroke-width="2" marker-end="url(#sched-arrow)" />

        <rect x="775" y="20" width="155" height="70" rx="6" fill="#5eead4" stroke="#0f766e" />
        <text x="852" y="44" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10.5" fill="#134e4a" text-anchor="middle">Run Lock Acquire</text>
        <text x="852" y="60" font-family="Segoe UI, sans-serif" font-size="9" fill="#115e59" text-anchor="middle">threading.Lock()</text>
        <text x="852" y="74" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#042f2e" text-anchor="middle">Prevents overlaps</text>

        <!-- Downward Loop to Execution -->
        <path d="M 852 90 L 852 140 L 480 140 L 480 165" fill="none" stroke="#0f766e" stroke-width="2" marker-end="url(#sched-arrow)" />
        <text x="660" y="132" font-family="Segoe UI, sans-serif" font-size="9" fill="#0f766e" text-anchor="middle">Lock acquired: executes pipeline crawl across approved portals</text>

        <!-- Lower Execution Layer -->
        <rect x="30" y="170" width="900" height="95" rx="8" fill="#f8fafc" stroke="#cbd5e1" />
        <text x="45" y="192" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#0f172a">AUTONOMOUS CRAWL, EXTRACTION &amp; TELEMETRY LOGGING</text>

        <rect x="45" y="205" width="265" height="48" rx="4" fill="#ffffff" stroke="#94a3b8" />
        <text x="177" y="224" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#334155" text-anchor="middle">1. Portal Crawl &amp; Validation</text>
        <text x="177" y="240" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Compliant fetch -> LLM -> Validator</text>

        <rect x="330" y="205" width="275" height="48" rx="4" fill="#ffffff" stroke="#94a3b8" />
        <text x="467" y="224" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#334155" text-anchor="middle">2. Stage into PostgreSQL</text>
        <text x="467" y="240" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Inserts into staged_schemes table</text>

        <rect x="625" y="205" width="290" height="48" rx="4" fill="#ffffff" stroke="#94a3b8" />
        <text x="770" y="224" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#334155" text-anchor="middle">3. Record Run History Telemetry</text>
        <text x="770" y="240" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#64748b" text-anchor="middle">Inserts row in agent_run_history (7 logged)</text>
      </svg>
    </div>
    """

def get_diagram_11_external_integrations() -> str:
    """Diagram 11: External Government Portal Integration Architecture."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 11.1: 5-Method Government &amp; Lending Portal Integration Architecture</div>
      <svg viewBox="0 0 960 320" width="100%" height="280" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="ext-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#0369a1" />
          </marker>
        </defs>

        <!-- Method Columns -->
        <rect x="20" y="20" width="170" height="260" rx="6" fill="#f0fdf4" stroke="#22c55e" />
        <rect x="20" y="20" width="170" height="28" rx="6" fill="#16a34a" />
        <text x="105" y="38" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#ffffff" text-anchor="middle">Method A: Direct API</text>
        <text x="30" y="65" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9" fill="#15803d">Status: Planned / Future</text>
        <text x="30" y="85" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534">Direct machine-to-machine webhooks or push notifications.</text>
        <text x="30" y="125" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534">Requires bilateral government MOU agreements &amp; API keys.</text>
        <text x="30" y="180" font-family="Segoe UI, sans-serif" font-size="8" fill="#475569">Target: JanSamarth, NSP API gateways.</text>

        <rect x="205" y="20" width="170" height="260" rx="6" fill="#f0fdf4" stroke="#22c55e" />
        <rect x="205" y="20" width="170" height="28" rx="6" fill="#16a34a" />
        <text x="290" y="38" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#ffffff" text-anchor="middle">Method B: Direct Polling</text>
        <text x="215" y="65" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9" fill="#15803d">Status: Planned / Future</text>
        <text x="215" y="85" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534">Periodic backend REST polling using application reference.</text>
        <text x="215" y="125" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534">Runs on background cadence to fetch status updates.</text>
        <text x="215" y="180" font-family="Segoe UI, sans-serif" font-size="8" fill="#475569">Target: State citizen portals with public check APIs.</text>

        <rect x="390" y="20" width="170" height="260" rx="6" fill="#eff6ff" stroke="#3b82f6" />
        <rect x="390" y="20" width="170" height="28" rx="6" fill="#2563eb" />
        <text x="475" y="38" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#ffffff" text-anchor="middle">Method C: Auth Inquiry</text>
        <text x="400" y="65" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9" fill="#1d4ed8">Status: Configured (7 Portals)</text>
        <text x="400" y="85" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#1e40af">Citizen authorizes platform to query status on their behalf.</text>
        <text x="400" y="125" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#1e40af">Preserves citizen authorization logs in database.</text>
        <text x="400" y="180" font-family="Segoe UI, sans-serif" font-size="8" fill="#475569">Target: PM-KISAN, e-Shram, PMAY MIS.</text>

        <rect x="575" y="20" width="175" height="260" rx="6" fill="#fdf4ff" stroke="#d946ef" />
        <rect x="575" y="20" width="175" height="28" rx="6" fill="#c026d3" />
        <text x="662" y="38" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#ffffff" text-anchor="middle">Method D: Browser-Assist</text>
        <text x="585" y="65" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9" fill="#86198f">Status: Operational &amp; Tested</text>
        <text x="585" y="85" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#701a75">Pre-fills search criteria, opens portal tab, provides return link.</text>
        <text x="585" y="125" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#701a75">Displays step-by-step checklist alongside government portal.</text>
        <text x="585" y="180" font-family="Segoe UI, sans-serif" font-size="8" fill="#475569">Target: myScheme, NSP scholarship tracking.</text>

        <rect x="765" y="20" width="175" height="260" rx="6" fill="#fffbeb" stroke="#f59e0b" />
        <rect x="765" y="20" width="175" height="28" rx="6" fill="#d97706" />
        <text x="852" y="38" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9.5" fill="#ffffff" text-anchor="middle">Method E: User-Assisted</text>
        <text x="775" y="65" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="9" fill="#b45309">Status: 100% Verified Live</text>
        <text x="775" y="85" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#92400e">Citizen logs updates, uploads ref number, confirms milestones.</text>
        <text x="775" y="125" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#92400e">Strict separation: user-reported vs official-verified.</text>
        <text x="775" y="180" font-family="Segoe UI, sans-serif" font-size="8" fill="#475569">Universal: Works across all 33 schemes and state portals.</text>
      </svg>
    </div>
    """

def get_diagram_12_deployment_architecture() -> str:
    """Diagram 12: Production Deployment & Infrastructure Topology."""
    return """
    <div class="diagram-wrapper">
      <div class="diagram-title">Figure 12.1: Production Containerized Multi-Tier Deployment Topology</div>
      <svg viewBox="0 0 960 340" width="100%" height="290" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="dep-arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f172a" />
          </marker>
        </defs>

        <!-- Internet & Cloudflare -->
        <rect x="30" y="30" width="150" height="70" rx="6" fill="#f8fafc" stroke="#64748b" />
        <text x="105" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#0f172a" text-anchor="middle">Public Internet</text>
        <text x="105" y="70" font-family="Segoe UI, sans-serif" font-size="9" fill="#475569" text-anchor="middle">DNS + Cloudflare CDN</text>
        <text x="105" y="85" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#059669" text-anchor="middle">SSL/TLS Termination</text>

        <line x1="180" y1="65" x2="230" y2="65" stroke="#0f172a" stroke-width="2" marker-end="url(#dep-arrow)" />

        <!-- Nginx Reverse Proxy -->
        <rect x="235" y="30" width="160" height="70" rx="6" fill="#eff6ff" stroke="#3b82f6" />
        <text x="315" y="55" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="11" fill="#1e40af" text-anchor="middle">Nginx Reverse Proxy</text>
        <text x="315" y="70" font-family="Segoe UI, sans-serif" font-size="9" fill="#2563eb" text-anchor="middle">Ports :80 &amp; :443</text>
        <text x="315" y="85" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#1d4ed8" text-anchor="middle">Gzip, Rate Limit, CSP</text>

        <!-- Fork to Frontend and Backend -->
        <path d="M 395 50 L 460 50 L 460 30 L 490 30" fill="none" stroke="#0f172a" stroke-width="1.5" marker-end="url(#dep-arrow)" />
        <path d="M 395 80 L 460 80 L 460 120 L 490 120" fill="none" stroke="#0f172a" stroke-width="1.5" marker-end="url(#dep-arrow)" />
        <path d="M 395 80 L 460 80 L 460 220 L 490 220" fill="none" stroke="#0f172a" stroke-width="1.5" marker-end="url(#dep-arrow)" />

        <!-- Static Frontend Container -->
        <rect x="495" y="10" width="230" height="55" rx="5" fill="#f0fdf4" stroke="#22c55e" />
        <text x="610" y="32" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#15803d" text-anchor="middle">Container 1: Vite Static Host</text>
        <text x="610" y="47" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">Serves compiled React SPA assets (dist/)</text>

        <!-- Backend API Container -->
        <rect x="495" y="95" width="230" height="65" rx="5" fill="#f0fdf4" stroke="#22c55e" />
        <text x="610" y="118" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#15803d" text-anchor="middle">Container 2: FastAPI App Server</text>
        <text x="610" y="133" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">Gunicorn + Uvicorn Workers (:8000)</text>
        <text x="610" y="147" font-family="Segoe UI, sans-serif" font-size="8" fill="#14532d" text-anchor="middle">Stateless REST API Engine</text>

        <!-- 24/7 Scheduler Worker Container -->
        <rect x="495" y="190" width="230" height="65" rx="5" fill="#f0fdf4" stroke="#22c55e" />
        <text x="610" y="213" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#15803d" text-anchor="middle">Container 3: 24/7 Worker Daemon</text>
        <text x="610" y="228" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#166534" text-anchor="middle">python -m app.agent.scheduler</text>
        <text x="610" y="242" font-family="Segoe UI, sans-serif" font-size="8" fill="#14532d" text-anchor="middle">Autonomous Crawl Loop + Mutual Lock</text>

        <!-- Managed Database -->
        <rect x="765" y="80" width="165" height="150" rx="6" fill="#f5f3ff" stroke="#8b5cf6" />
        <rect x="765" y="80" width="165" height="26" rx="6" fill="#6d28d9" />
        <text x="847" y="98" font-family="Segoe UI, sans-serif" font-weight="bold" font-size="10" fill="#ffffff" text-anchor="middle">Managed PostgreSQL 16</text>
        <text x="775" y="125" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#5b21b6">Connection Pool (5-10)</text>
        <text x="775" y="145" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#5b21b6">Automated Daily Backups</text>
        <text x="775" y="165" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#5b21b6">Read Replicas for Search</text>
        <text x="775" y="185" font-family="Segoe UI, sans-serif" font-size="8.5" fill="#5b21b6">Point-in-Time Recovery</text>
        <text x="775" y="210" font-family="Segoe UI, sans-serif" font-size="8" fill="#475569">VPC Private Subnet Only</text>

        <!-- Database Connectors -->
        <line x1="725" y1="130" x2="760" y2="130" stroke="#6d28d9" stroke-width="1.5" marker-end="url(#dep-arrow)" />
        <line x1="725" y1="220" x2="760" y2="190" stroke="#6d28d9" stroke-width="1.5" marker-end="url(#dep-arrow)" />

        <text x="480" y="315" font-family="Segoe UI, sans-serif" font-size="9" fill="#64748b" text-anchor="middle">Isolated Docker bridge network ensures zero external exposure of PostgreSQL or internal workers.</text>
      </svg>
    </div>
    """

