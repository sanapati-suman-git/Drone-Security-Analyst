from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import initialize_database
from backend.routes import (
    alerts,
    analyst,
    observations,
    system,
    telemetry,
    videos,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="Drone Security Analyst API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
    "https://drone-security-analyst-gamma.vercel.app",
    "https://drone-security-analyst-hphwsvo20-suman-f510.vercel.app"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(system.router, prefix="/api")
app.include_router(videos.router, prefix="/api")
app.include_router(observations.router, prefix="/api")
app.include_router(alerts.router, prefix="/api")
app.include_router(telemetry.router, prefix="/api")
app.include_router(analyst.router, prefix="/api")
