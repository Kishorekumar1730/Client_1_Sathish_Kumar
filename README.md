# GovSchemes & Loans Recommendation Portal

## Purpose
This project is a responsive web-based Recommendation MVP designed to help citizens discover relevant Government Schemes and Loans using profile and eligibility matching.

## System Architecture
The application uses a strict, modular decoupled architecture:
*   **Frontend**: React (Vite) + Tailwind CSS (v4) + React Router + React Hook Form + Zod validation.
*   **Backend**: Python FastAPI + Pydantic + SQLAlchemy + Alembic.
*   **Database**: PostgreSQL.
*   **Recommendation Engine**: A decoupled Python rules-based engine engineered for future ML interchangeability.

## Technology Stack
*   **Node.js / npm**: Managing frontend dependencies.
*   **Python 3.11+**: Managing backend runtime and ML-ready environment.
*   **FastAPI / Uvicorn**: High-performance REST API.
*   **SQLAlchemy / Alembic**: Database abstraction and migrations.

## Setup Requirements
1.  Node.js (v18+)
2.  Python (v3.11+)
3.  PostgreSQL Server

## Environment Variables
Environment variables should be created from the provided templates:
*   Copy `frontend/.env.example` to `frontend/.env.local`
*   Copy `backend/.env.example` to `backend/.env`

*Warning: Never commit real credentials to source control.*

## Database Setup & Migrations
1.  Ensure PostgreSQL is running and the database matches your `.env` configuration.
2.  Activate your Python virtual environment: `cd backend && .\venv\Scripts\activate`
3.  Run migrations: `alembic upgrade head`

## Development Commands
*   **Frontend**: `cd frontend && npm run dev`
*   **Backend**: `cd backend && .\venv\Scripts\activate && uvicorn main:app --reload`

## Testing Instructions (Planned)
*   **Frontend**: Vitest (Unit tests) & Playwright (E2E)
*   **Backend**: Pytest

## Deployment Guidance
*   **Frontend**: Static build (`npm run build`) deployable via Nginx, Vercel, or AWS S3.
*   **Backend**: Docker container utilizing Uvicorn/Gunicorn, orchestrated via AWS ECS, Azure App Service, or equivalent.
*   **Database**: Managed PostgreSQL instance (e.g., AWS RDS, Supabase).
