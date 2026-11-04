# GovSchemes API Backend

This is the FastAPI backend for the GovSchemes recommendation platform.

## Running the Backend Server

### Option A: Using the Virtual Environment (Recommended)
From the `backend` folder:
```powershell
# 1. Activate virtual environment
.\venv\Scripts\activate

# 2. Run the development server
uvicorn main:app --reload
```
Or run directly via venv path without activating:
```powershell
.\venv\Scripts\uvicorn main:app --reload
```

### Option B: Installing / Syncing Dependencies
If needed, all backend dependencies can be re-installed via:
```powershell
pip install -r requirements.txt
```


## Database Migrations (Alembic)

The project uses SQLAlchemy for ORM and Alembic for database migrations. The database schema relies on PostgreSQL.

### 1. Generating a new migration
When you make changes to `app/db/models.py`, generate a new migration file:
```bash
# Activate your virtual environment first
.\venv\Scripts\activate

# Generate the migration script
alembic revision --autogenerate -m "Description of your changes"
```

### 2. Applying migrations
To apply pending migrations to your local database (make sure your `.env` contains the valid `POSTGRES_*` connection variables):
```bash
alembic upgrade head
```

### 3. Rolling back migrations
If a migration causes issues, you can downgrade the database safely:
```bash
# Rollback one step
alembic downgrade -1

# Rollback to a specific revision
alembic downgrade <revision_id>
```

### 4. Safe Health Check
You can test the connectivity to the database and ensure migrations have succeeded by hitting the health endpoint:
```bash
curl http://localhost:8000/api/v1/health
```
