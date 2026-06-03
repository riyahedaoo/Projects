"""
Smart Spender API — Credit Card Decision Engine
Run: uvicorn api.main:app --reload
"""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.config import DB_PATH
from api.db.database import engine
from api.db.models import Base
from api.db.seed import seed_all
from api.routers import recommend, users, cards, transactions, insights, auth

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Seed DB on first run (if DB file doesn't exist)
    if not DB_PATH.exists():
        print("Seeding database from CSVs...")
        seed_all()
        print("Done.")
    else:
        # Ensure tables exist
        Base.metadata.create_all(bind=engine)

    # Initialize OpenAI client if key is available
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key and not api_key.startswith("sk-your"):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            recommend.set_openai_client(client)
            print("OpenAI connected — full parsing enabled")
        except Exception as e:
            print(f"OpenAI init failed: {e}")
    else:
        print("No OpenAI key — using local merchant map only")

    yield


app = FastAPI(
    title="Smart Spender",
    description="AI-powered credit card decision engine for maximizing savings",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(recommend.router)
app.include_router(users.router)
app.include_router(cards.router)
app.include_router(transactions.router)
app.include_router(insights.router)


@app.get("/")
def root():
    return {
        "app": "Smart Spender",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
