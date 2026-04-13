from fastapi import APIRouter

router = APIRouter(prefix="/receipts", tags=["receipts"])

# TODO (2주차 Phase 2):
# - POST   /receipts/upload  영수증 업로드 및 OCR 분석 (2-2)
# - GET    /receipts         목록 조회 (2-4)
# - GET    /receipts/{id}    상세 조회 (2-5)
# - PUT    /receipts/{id}    수정 (2-6)
# - DELETE /receipts/{id}    삭제 (2-7)
