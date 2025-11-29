from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import links, health
import os

app = FastAPI(title="TinyLink - FastAPI Backend")

origins = os.getenv("CORS_ORIGINS", "*").split(",") if os.getenv("CORS_ORIGINS") else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(links.router, prefix="/api/links", tags=["links"])
app.include_router(health.router, prefix="/", tags=["health"])