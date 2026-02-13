"""FastAPI application: API and CORS."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import api

app = FastAPI(title="AI Trading Agent API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api.router, tags=["api"])


@app.get("/")
def root():
    return {"status": "ok", "message": "AI Trading Agent API"}
