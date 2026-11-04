# Phase 1: Technical Assessment & System Architecture

## 1. Detected Environment & Existing State
*   **Operating System**: Windows.
*   **Current State**: The repository currently contains a partially bootstrapped **Next.js 15 (React)** full-stack application initialized in the root directory (`/src/app`, `/public`, `package.json`, etc.). 
*   **Existing Tools**: Node.js, TypeScript, ESLint, Vanilla CSS design system (in `globals.css` and `page.css`), and an interrupted Prisma ORM initialization.

## 2. Conflicts & Architectural Shift
There is a **direct conflict** between the initially approved Next.js/Vanilla CSS stack and the newly enforced Phase 1 requirements. The new mandate strictly requires a split architecture using **Vite + Tailwind CSS** for the frontend and a **Python FastAPI** service for the backend. 

To comply with the new Source of Truth, the current Next.js structure must be removed or archived, and the workspace must be restructured into discrete `/frontend` and `/backend` directories.

## 3. Proposed Modular Full-Stack Architecture

### 3.1. Frontend Architecture (`/frontend`)
*   **Framework**: React (Bootstrapped with Vite for fast HMR and minimal overhead).
*   **Routing**: React Router (Client-side routing).
*   **Styling**: Tailwind CSS (Utility-first styling to ensure rapid, responsive UI development).
*   **Form Management & Validation**: React Hook Form coupled with Zod (for strict client-side type safety and validation).
*   **API Client**: Axios (for communicating with the FastAPI backend).
*   **Separation of Concerns**: Components will be split into UI primitives (dumb components) and feature blocks (smart components managing state).

### 3.2. Backend Architecture (`/backend`)
*   **Framework**: Python FastAPI (High-performance, async-ready, automatic OpenAPI docs).
*   **Validation**: Pydantic (Strict runtime type checking).
*   **Database ORM**: SQLAlchemy (for complex relational queries).
*   **Database Migrations**: Alembic.
*   **Primary Database**: PostgreSQL.
*   **Security**: JWT (JSON Web Tokens) for stateless, secure admin authentication. Passwords hashed via bcrypt.

### 3.3. Recommendation/Scoring Engine (MVP vs. Future ML)
*   **MVP Strategy**: A modular Python service (`services/recommendation.py`) implementing a strict, rule-based scoring algorithm. It will accept the Pydantic `UserProfile` schema and return eligible schemes based on hardcoded/DB-driven rules.
*   **Future-Proofing**: Because the backend is Python-based (the dominant language for ML) and the logic is decoupled behind a REST interface, upgrading this rules engine to a real ML model (e.g., scikit-learn, PyTorch) later will require zero changes to the frontend or the core database schema.

## 4. Execution Plan
1.  **Cleanup**: Wipe the Next.js files from the root to prevent contamination.
2.  **Frontend Init**: Run `npm create vite@latest frontend -- --template react-ts` and install Tailwind.
3.  **Backend Init**: Create a Python virtual environment, install FastAPI, Uvicorn, SQLAlchemy, Alembic, and setup the `/backend` folder structure.
