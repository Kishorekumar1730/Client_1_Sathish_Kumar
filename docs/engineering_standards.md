# Engineering Standards & Conventions

## 1. Error Handling Strategy
*   **Backend (FastAPI)**: All expected business logic errors must raise a custom exception that is caught by a global exception handler. The global handler will return standardized JSON responses using HTTP status codes (e.g., 400 for Validation, 404 for Not Found, 500 for Internal).
*   **Frontend (React)**: Axios interceptors must be used to catch global API errors (e.g., 401 Unauthorized redirecting to login). Local component errors must be caught using React Error Boundaries.

## 2. API Response Conventions
All REST API responses should follow a predictable wrapper format (unless returning binary streams):

**Success Format:**
```json
{
  "status": "success",
  "data": { ... },
  "message": "Optional success message"
}
```

**Error Format:**
```json
{
  "status": "error",
  "error_code": "RESOURCE_NOT_FOUND",
  "message": "The requested scheme could not be found.",
  "details": []
}
```

## 3. Logging Strategy
*   **Backend**: Use Python's standard `logging` module configured in `app/core/config.py`. Log at `INFO` level for production, `DEBUG` for development. Sensitive user PII must be scrubbed before logging.
*   **Frontend**: Use a dedicated logger utility (`frontend/src/utils/logger.ts`) instead of direct `console.log`. This allows disabling logs in production or piping them to an observability tool (e.g., Sentry).

## 4. Coding Standards
*   **TypeScript (Frontend)**: Strict mode enabled. No `any` types allowed. Interfaces must be prefixed with `I` (e.g., `IScheme`) or implicitly typed via Zod schemas.
*   **Python (Backend)**: Enforce PEP-8 using `ruff` or `flake8`. All functions must have type hints. Pydantic models must be used for all I/O boundary validation.

## 5. Abstraction Principles
*   **No Premature Abstraction**: Do not abstract an API call into a multi-layered repository pattern unless the logic requires significant orchestration across multiple models. For simple CRUD, calling SQLAlchemy directly from the endpoint router is acceptable for the MVP.
