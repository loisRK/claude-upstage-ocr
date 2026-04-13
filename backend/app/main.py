from fastapi import FastAPI

from app.routers import receipts, stats, categories

app = FastAPI(
    title="AI 영수증 지출 관리 시스템",
    description="Upstage Vision LLM 기반 영수증 OCR 및 지출 추적 API",
    version="1.0.0",
)

# TODO (1주차 작업 1-4): CORS 미들웨어 설정
# from fastapi.middleware.cors import CORSMiddleware

app.include_router(receipts.router, prefix="/api")
app.include_router(stats.router, prefix="/api")
app.include_router(categories.router, prefix="/api")


@app.get("/api/health", tags=["health"])
def health_check():
    return {"status": "ok"}
