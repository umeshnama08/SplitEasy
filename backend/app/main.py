"""Application entry point. Run with: uvicorn app.main:app --reload"""

import logging

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers import auth

logger = logging.getLogger(__name__)

app = FastAPI(title="SplitEasy API")

# CORS lets the browser app on another origin (the Vite dev server) call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],  # includes the Authorization header used for JWT
)

app.include_router(auth.router)


# The decorator registers the function as a route, like Route::get() in Laravel.
# A plain `def` route runs in a thread pool, so blocking database calls are fine here.
@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    # Depends() is dependency injection: FastAPI calls get_db and passes in the result.
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        # Log the real error, but don't expose database details to the client.
        logger.exception("Health check: database connection failed")
        raise HTTPException(status_code=503, detail="Database unavailable")

    # A returned dict is converted to JSON automatically.
    return {"status": "ok", "database": "ok"}
