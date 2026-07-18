import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.client import init_db, close_db
from app.agent.checkpointer import init_checkpointer, close_checkpointer
from app.routers import onboarding


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: connect to DB + checkpointer. Shutdown: close both."""
    await init_db()          # runs when server starts
    init_checkpointer()      # opens the LangGraph checkpoint pool
    yield                    # server handles requests here
    close_checkpointer()     # runs when server stops
    await close_db()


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
