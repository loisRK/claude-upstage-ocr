from fastapi import APIRouter

router = APIRouter(prefix="/stats", tags=["stats"])

# TODO (2주차 Phase 2):
# - GET /stats/summary  기간별·카테고리별 지출 통계 (2-8)
