# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

**AI 영수증 지출 관리 시스템 (Receipt Intelligence & Expense Tracker)**

영수증 이미지/PDF를 Upstage Vision LLM으로 자동 분석하여 지출 데이터를 구조화·저장·시각화하는 웹 애플리케이션. 현재 **기획 단계**이며 코드가 아직 작성되지 않았다. `PRD.md`와 `개요서.md`가 설계 기준 문서다.

---

## 개발 환경 설정

### 백엔드 (FastAPI)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp ../.env .env                 # UPSTAGE_API_KEY 환경변수 필요
uvicorn app.main:app --reload --port 8000
```

### 프론트엔드 (React + Vite)

```bash
cd frontend
npm install
npm run dev                     # 개발 서버 http://localhost:5173
npm run build                   # 운영 빌드
npm run preview                 # 빌드 결과 미리보기
```

### 환경변수

`.env` 파일은 `backend/` 디렉터리에 위치하며 반드시 환경변수로만 관리한다.

| 변수명 | 설명 |
|--------|------|
| `UPSTAGE_API_KEY` | Upstage Vision LLM API 키 |

---

## 아키텍처

```
Browser (React + Vite)
    │  HTTP/Axios
    ▼
FastAPI (backend/app/)
    ├── routers/        ← 엔드포인트 레이어
    ├── services/ocr.py ← LangChain + Upstage Vision LLM
    ├── models.py       ← SQLAlchemy ORM
    ├── schemas.py      ← Pydantic 요청/응답 스키마
    └── database.py     ← SQLite 연결
```

### 핵심 데이터 흐름

1. 프론트엔드 → `POST /api/receipts/upload` (multipart/form-data)
2. `services/ocr.py` → Upstage Vision LLM으로 이미지 분석 → JSON 구조화
3. 추출 결과를 `receipts` + `receipt_items` 테이블에 저장, 이미지 원본은 `backend/uploads/receipts/`에 저장
4. 프론트엔드에서 편집 폼으로 수정 후 `PUT /api/receipts/{id}` 재저장

### DB 스키마 (SQLite)

- **`receipts`**: `id`, `store_name`, `date`, `total_amount`, `category`, `image_path`, `raw_json`, `created_at`
- **`receipt_items`**: `id`, `receipt_id` (FK), `item_name`, `quantity`, `unit_price`, `total_price`
- `receipt_items` 삭제는 `receipts` cascade로 처리

### API 엔드포인트

| 메서드 | URL | 설명 |
|--------|-----|------|
| POST | `/api/receipts/upload` | 영수증 업로드 + OCR 분석 |
| GET | `/api/receipts` | 목록 조회 (필터·페이지네이션) |
| GET | `/api/receipts/{id}` | 상세 조회 |
| PUT | `/api/receipts/{id}` | 수정 |
| DELETE | `/api/receipts/{id}` | 삭제 |
| GET | `/api/stats/summary` | 기간별·카테고리별 통계 |
| GET | `/api/categories` | 카테고리 목록 |

---

## 프론트엔드 구조

```
frontend/src/
├── api/client.js          ← Axios 인스턴스 + 공통 에러 핸들러
├── pages/                 ← 5개 화면 (Dashboard, Upload, ReceiptList, ReceiptDetail, Stats)
└── components/
    ├── common/            ← Toast, Spinner, ConfirmDialog
    ├── charts/            ← MonthlyBarChart, CategoryPieChart, DailyLineChart (Recharts)
    └── receipts/          ← UploadZone, ReceiptTable, ReceiptFilter, ReceiptForm, ImageModal
```

### 디자인 시스템 핵심 규칙

- **Primary 색상**: `indigo-600` / 호버 `indigo-700`
- **배경**: `slate-50`, 카드 `bg-white rounded-2xl shadow-sm border border-slate-200 p-6`
- **레이아웃**: 좌측 240px 고정 사이드바 + `max-w-6xl` 콘텐츠 영역
- **토스트**: 성공 `emerald-500` / 오류 `red-500` / 경고 `amber-500`, 우측 하단 fixed, 3초 후 소멸
- **파일 업로드 영역**: 기본 `border-dashed border-slate-300`, 드래그 오버 시 `border-indigo-400 bg-indigo-50`

---

## 개발 우선순위

| 등급 | 기능 | 완료 시점 |
|------|------|-----------|
| P0 (Critical) | OCR 업로드(F-01), CRUD(F-02) | 2주차 |
| P1 (High) | 수동 수정(F-06), 목록 조회(F-03) | 3주차 |
| P2 (Medium) | 통계 차트(F-04), 이미지 관리(F-05) | 4주차 |

---

## 작업 후 PRD.md 반영 규칙

코드 작업이 완료되면 **반드시** `PRD.md`를 최신 상태로 업데이트한다.

- **기능 구현 완료** 시 → 해당 기능의 상태를 "완료"로 표시
- **API 엔드포인트 변경** 시 → PRD의 API 명세 섹션 수정
- **DB 스키마 변경** 시 → PRD의 데이터 모델 섹션 수정
- **새로운 제약·결정 사항 발생** 시 → PRD의 제약 사항 섹션에 추가
- **아키텍처 변경** 시 → PRD의 시스템 구조 섹션 수정

PRD.md 수정 후 변경된 항목을 응답 마지막에 간략히 명시한다.

---

## 주요 제약 및 결정 사항

- 파일 업로드 허용 형식: `image/jpeg`, `image/png`, `application/pdf` (최대 10MB)
- 업로드 실패·OCR 실패 시 서버에서 업로드된 파일 cleanup 처리 필요
- OCR 타임아웃: 30초 설정, 사용자에게 재시도 안내
- 다중 사용자·인증(JWT)은 v1.0 범위 외 — 단일 사용자 기준으로 구현
- 페이지네이션 기본값: 페이지당 20건
