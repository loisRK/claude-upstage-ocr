from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app.models import Base  # noqa: F401 — 모델 등록을 위해 import 필요
from app.routers import receipts, stats, categories

# 앱 시작 시 DB 테이블 자동 생성
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI 영수증 지출 관리 시스템",
    description="Upstage Vision LLM 기반 영수증 OCR 및 지출 추적 API",
    version="1.0.0",
)

# CORS — 개발 환경: Vite 개발 서버 허용 / 운영 환경: 도메인 제한 필요
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(receipts.router, prefix="/api")
app.include_router(stats.router, prefix="/api")
app.include_router(categories.router, prefix="/api")


@app.get("/api/health", tags=["health"])
def health_check():
    return {"status": "ok"}
