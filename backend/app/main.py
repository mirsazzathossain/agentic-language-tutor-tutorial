import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.client import init_db, close_db
from app.routers import onboarding


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: connect to DB. Shutdown: close pool."""
    await init_db()          # runs when server starts
    yield                    # server handles requests here
    await close_db()         # runs when server stops


app = FastAPI(title="Agentic Language Tutor", lifespan=lifespan)

cors_origins = os.environ.get("CORS_ORIGINS", "http://localhost:3001").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(onboarding.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
