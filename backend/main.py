import sys
from pathlib import Path

# 루트에서 `uvicorn backend.main:app` 실행 시에도 내부 import가 작동하도록
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from routers import upload, expenses

load_dotenv()

app = FastAPI(title="Receipt Expense Tracker API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://*.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api")
app.include_router(expenses.router, prefix="/api")


@app.get("/")
def root():
    return {"message": "Receipt Expense Tracker API", "docs": "/docs"}


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
