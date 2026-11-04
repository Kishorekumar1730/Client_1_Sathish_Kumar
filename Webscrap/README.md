# GovSchemes AI Agent — Phase 1 Backend Foundation

Autonomous, production-oriented backend agent service for the **GovSchemes** government schemes and credit-linked loans recommendation platform.

---

## 1. Project Purpose

GovSchemes is an initiative to centralize and simplify discovery and eligibility evaluation for Indian citizens, entrepreneurs, students, farmers, and women seeking government welfare schemes, direct financial subsidies, and loan programs.

This backend agent operates as an independent, modular background service responsible for:
- Connecting safely and non-destructively to the existing PostgreSQL database (`govschemes`).
- Verifying the schema and data models for schemes, categories, and eligibility rules.
- Providing safe health and diagnostic telemetry without leaking credentials or internal infrastructure details.
- Laying the foundation for future autonomous portal discovery, web-scraping, and question-answering capabilities.

---

## 2. Architecture

```
webscrab/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   └── health.py              # GET /health and GET /health/database
│   │   └── __init__.py
│   ├── core/
│   │   ├── config.py                  # Pydantic Settings, safe URI generation, SecretStr
│   │   ├── logging.py                 # Structured logging & automated secret redaction filter
│   │   └── __init__.py
│   ├── db/
│   │   ├── database.py                # SQLAlchemy engine with conservative connection pool
│   │   ├── models.py                  # Declarative ORM models (Category, Scheme)
│   │   └── __init__.py
│   ├── repositories/
│   │   ├── scheme_repository.py       # Read-only repository (counts, pagination, lookups)
│   │   └── __init__.py
│   ├── schemas/
│   │   ├── category.py                # Pydantic serialization models for categories
│   │   ├── health.py                  # Safe liveness & database diagnostic schemas
│   │   ├── scheme.py                  # Pydantic models for schemes and loans
│   │   └── __init__.py
│   ├── services/
│   │   ├── database_health.py         # Read-only PostgreSQL connection & schema auditor
│   │   └── __init__.py
│   ├── __init__.py
│   └── main.py                        # FastAPI entrypoint, lifespan, CORS, and routing
├── docs/                              # Project technical specs & database documentation
├── scripts/
│   └── verify_database.py             # Standalone CLI tool to probe DB and inspect schema
├── tests/
│   ├── conftest.py                    # Pytest configuration & in-memory SQLite fixtures
│   ├── test_config.py                 # Configuration validation & credential masking tests
│   ├── test_database_health.py        # Safe database inspection & failure recovery tests
│   ├── test_health.py                 # HTTP health endpoint & status code tests
│   ├── test_logging.py                # Secret redaction filter tests
│   └── test_repository.py             # Read-only repository queries & synthetic properties
├── .env.example                       # Reference template for environment variables
├── .gitignore                         # Secret protection & artifact exclusion rules
├── requirements.txt                   # Pinned, compatible package dependencies
└── README.md                          # Project documentation
```

### Key Architectural Safeguards
1. **Zero Modification Guarantee**: Strictly read-only operations during Phase 1. No `CREATE`, `DROP`, `ALTER`, `TRUNCATE`, `INSERT`, `UPDATE`, or `DELETE` against the existing database.
2. **Credential Redaction Filter**: Every log entry and HTTP response passes through sanitization filters that replace passwords, tokens, and database authentication segments with `***`.
3. **Conservative Connection Pooling**: Configured with a default pool size of 5 and max overflow of 5 (`pool_pre_ping=True`) to avoid connection exhaustion on the PostgreSQL server.

---

## 3. Technology Stack & Requirements

- **Python**: Python 3.11+ (Tested and verified on Python 3.13.3)
- **FastAPI**: 0.115.12 (REST API Framework)
- **Uvicorn**: 0.34.3 (ASGI Web Server)
- **SQLAlchemy**: 2.0.44 (Database ORM & Metadata Inspection)
- **psycopg2-binary**: 2.9.12 (PostgreSQL Driver)
- **Pydantic / Pydantic Settings**: 2.11.6 / 2.14.1 (Settings & Data Validation)
- **pytest**: 9.1.1 (Automated Test Framework)

---

## 4. Environment Variable Configuration

Create a local `.env` file in the project root by copying the template:

```bash
copy .env.example .env
```

Configure your PostgreSQL database parameters in `.env`:

| Variable | Default Value | Description |
|---|---|---|
| `ENVIRONMENT` | `development` | Deployment environment (`development` / `production`) |
| `POSTGRES_SERVER` | `localhost` | PostgreSQL host address |
| `POSTGRES_PORT` | `5432` | PostgreSQL port |
| `POSTGRES_DB` | `govschemes` | Existing database name |
| `POSTGRES_USER` | `postgres` | Database user (or restricted role `govschemes_scraper`) |
| `POSTGRES_PASSWORD` | *(None)* | Database password (kept secure via `SecretStr`) |
| `DATABASE_URL` | *(None)* | Optional full URI override (`postgresql+psycopg2://...`) |
| `DB_POOL_SIZE` | `5` | Maximum active connections in pool (range 1–20) |
| `DB_MAX_OVERFLOW` | `5` | Maximum temporary overflow connections |
| `DB_POOL_TIMEOUT` | `10` | Timeout in seconds when acquiring connection |
| `DB_POOL_RECYCLE` | `1800` | Connection recycle period in seconds (30 minutes) |

> **Security Rule**: The `.env` file is excluded from version control via `.gitignore`. Never commit credentials.

---

## 5. Installation Steps

1. **Verify Python 3.11+ is installed**:
   ```bash
   python --version
   ```

2. **Install required dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 6. Local Startup Command

Start the FastAPI backend agent using Uvicorn:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive API documentation (Swagger UI) is available at:
- `http://localhost:8000/docs`
- `http://localhost:8000/redoc`

---

## 7. Testing

Execute the automated test suite with pytest:

```bash
pytest -v
```

The test suite executes against an isolated in-memory test database and covers:
- Application startup and lifespan logging.
- Liveness health endpoint (`GET /health`).
- Database health endpoint (`GET /health/database`) with sanitized failure handling.
- Configuration parsing, default fallbacks, and SecretStr password masking.
- Automatic redaction of passwords, tokens, and URIs in logs.
- Schema verification and discrepancy detection against documented column sets.
- Read-only repository lookups and ORM synthetic properties (`category`, `key_benefit`).

---

## 8. Database Connection Verification Instructions

### Option A: Standalone CLI Tool
Run the included verification script:

```bash
python scripts/verify_database.py
```

This performs a safe, read-only check:
1. Pings the database server via `SELECT 1;`.
2. Inspects physical table existence (`schemes`, `categories`, `enquiries`, `admin_users`, `alembic_version`).
3. Compares all 30 columns of `schemes` and 6 columns of `categories` against the architectural specification.
4. Reads record counts and table permissions without mutating any data.
5. Displays the sanitized diagnostic output.

### Option B: HTTP Diagnostic Endpoint
Send a request to the running service:

```bash
curl http://localhost:8000/health/database
```

Expected healthy response:
```json
{
  "status": "healthy",
  "connected": true,
  "database_name": "govschemes",
  "response_time_ms": 14.2,
  "tables_found": [
    "admin_users",
    "alembic_version",
    "categories",
    "enquiries",
    "schemes"
  ],
  "schema_verified": true,
  "message": "Database connected successfully. All expected tables, columns, and read permissions verified.",
  "details": {
    "database_dialect": "postgresql",
    "target_safe_uri": "postgresql+psycopg2://postgres:***@localhost:5432/govschemes",
    "schemes_columns_count": 30,
    "categories_columns_count": 6,
    "record_counts": {
      "schemes_count": 33,
      "categories_count": 5
    }
  }
}
```

---

## 9. Current Limitations (Phase 1)

1. **Read-Only Scope**: In adherence to Phase 1 boundaries, write operations (inserting, updating, or deleting schemes) are disabled.
2. **PostgreSQL Authentication Required**: PostgreSQL is listening on `localhost:5432`, but requires valid credentials in `.env` to complete live schema inspection against the local database.
3. **No Ingestion Pipeline**: Autonomous web crawlers, AI document extractors, link verifiers, and background schedulers are not yet implemented.

---

## 10. Next Development Milestone (Phase 2 Preview)

- **Phase 2 — Autonomous Portal Discovery & Source Registry**:
  - Implement the compliant portal discovery pipeline targeting official government sources (myScheme, India.gov.in, National Scholarship Portal, JanSamarth).
  - Implement robots.txt compliance, rate limiting, and SSRF defenses.
  - Implement candidate scheme extraction and deduplication logic before staging records.
