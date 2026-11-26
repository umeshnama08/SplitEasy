# SplitEasy

A learning POC: a tiny Splitwise clone.

The developer is a PHP/Laravel backend developer who is learning Python FastAPI and React.
Comparisons with Laravel are a useful way to explain new ideas.

## Stack

- **Backend** (`/backend`): FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, PostgreSQL (via docker-compose)
- **Frontend** (`/frontend`): React, Vite, React Router, Axios

## Rules

- Keep code simple and readable. No over-engineering.
- Store money as integer paise (₹10.50 is `1050`). Never use floats for money.
- Every protected route uses JWT.
- Only members of a group can access that group's data.
- Add short comments that explain Python/FastAPI concepts.
- Do one feature at a time.

## Backend

Run from `/backend`:

```bash
python3 -m venv .venv && source .venv/bin/activate   # create once, activate in each new terminal
pip install -r requirements.txt
cp .env.example .env                                 # first time only, then set your own values
uvicorn app.main:app --reload                        # http://localhost:8000/docs
```

Folders in `backend/app/`: `models/`, `schemas/`, `routers/`, `services/`, `core/`.

Tests (from `/backend`, with the database running): `pytest`. They use a separate `spliteasy_test` database.

Protect a route with `current_user: User = Depends(get_current_user)` from `app/core/security.py`.

Migrations (from `/backend`):

```bash
alembic upgrade head                              # apply
alembic revision --autogenerate -m "message"      # create after changing models, then review the file
alembic downgrade -1                              # undo the last one
```

New models must be imported in `app/models/__init__.py`, or Alembic won't see them.

## Frontend

Run from `/frontend` (JavaScript, plain CSS):

```bash
npm install
cp .env.example .env      # first time only; VITE_API_URL is the backend's address
npm run dev               # http://localhost:5173 (the only origin CORS allows)
npm run lint
```

Make API calls through `src/api/client.js` (it adds the token), and get the user from `useAuth()`.

## Local database

```bash
cp .env.example .env      # first time only, then set your own values
docker compose up -d      # start PostgreSQL on port 5432
docker compose down       # stop it (data stays in the named volume)
```
