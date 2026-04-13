# PRD: AI 영수증 지출 관리 시스템

**Receipt Intelligence & Expense Tracker**

| 항목 | 내용 |
|------|------|
| 문서 버전 | v1.0.0 |
| 작성일 | 2026-04-13 |
| 상태 | 검토 중 |
| 대상 독자 | 개발팀, 디자인팀, 이해관계자 |

---

## 1. 배경 및 문제 정의

### 1.1 문제 상황

현재 개인 지출 관리 방식은 크게 두 가지로, 둘 다 사용자 피로도가 높다.

- **수기 가계부**: 항목을 직접 기입해야 하므로 지속성이 낮다.
- **기존 가계부 앱**: 영수증을 보며 금액과 항목을 수동 입력해야 한다.

영수증을 촬영하거나 PDF로 보관하는 습관은 이미 보편화됐지만, 이를 자동으로 데이터화하는 도구가 없다.

### 1.2 해결 접근

Upstage Vision LLM을 통해 영수증 이미지/PDF를 자동 분석하고, 구조화된 지출 데이터로 저장·시각화한다. 사용자는 **촬영 또는 파일 업로드 한 번**으로 지출 기록을 완료한다.

---

## 2. 목표 및 성공 지표

### 2.1 제품 목표

| # | 목표 | 설명 |
|---|------|------|
| G1 | 입력 부담 제거 | 영수증 업로드만으로 지출 기록 완료 |
| G2 | 데이터 정확성 확보 | OCR 추출 결과의 높은 정확도 달성 |
| G3 | 소비 패턴 가시화 | 차트 기반 지출 현황 즉시 파악 |
| G4 | 안정적인 데이터 보존 | 모든 지출 기록을 DB에 영속 저장 |

### 2.2 성공 지표 (KPI)

| 지표 | 목표값 | 측정 방법 |
|------|--------|-----------|
| OCR 필드 추출 정확도 | 상호명·합계 기준 90% 이상 | 테스트셋 대비 정답률 |
| 영수증 처리 응답 시간 | 10초 이내 (p95) | API 응답 시간 로그 |
| 업로드 성공률 | 99% 이상 | 에러 응답 비율 |
| 지출 목록 로딩 시간 | 1초 이내 | 프론트엔드 성능 측정 |

---

## 3. 사용자 정의

### 3.1 타겟 사용자

**Primary: 개인 지출 관리를 원하는 직장인 / 대학생**

- 영수증을 자주 받지만 가계부 기록은 귀찮다.
- 카테고리별 소비 패턴을 파악하고 싶다.
- 스마트폰 또는 PC에서 편리하게 사용하고 싶다.

### 3.2 사용자 시나리오 (User Journey)

```
1. 식당에서 식사 후 영수증 수령
      ↓
2. 앱에서 영수증 이미지 업로드 (드래그앤드롭 또는 파일 선택)
      ↓
3. AI가 자동으로 상호명, 날짜, 항목, 금액 추출 (로딩)
      ↓
4. 추출 결과 확인 → 필요 시 수정 → 저장
      ↓
5. 대시보드에서 이번 달 식비 현황 확인
```

---

## 4. 기능 요구사항

### 4.1 영수증 업로드 및 OCR 분석 [F-01]

**우선순위: 최상 (Must Have)**

| 항목 | 내용 |
|------|------|
| 지원 파일 형식 | JPG, PNG, PDF |
| 파일 크기 제한 | 최대 10MB |
| 업로드 방식 | 드래그앤드롭, 파일 선택 버튼 |
| 처리 엔진 | Upstage Vision LLM (via LangChain) |

**추출 필드 명세:**

| 필드 | 타입 | 필수 여부 | 설명 |
|------|------|-----------|------|
| `date` | string (YYYY-MM-DD) | 필수 | 구매 날짜 |
| `store_name` | string | 필수 | 상호명 |
| `items` | array | 필수 | 구매 항목 목록 |
| `items[].name` | string | 필수 | 상품명 |
| `items[].quantity` | integer | 선택 | 수량 (기본값 1) |
| `items[].price` | number | 필수 | 단가 |
| `total` | number | 필수 | 합계 금액 |
| `category` | string | 선택 | 지출 카테고리 |

**인식 불가 처리:**
- OCR 실패 시 사용자에게 명확한 오류 메시지 표시
- 부분 인식 성공 시 인식된 필드만 자동 채우고 미인식 필드는 수동 입력 유도

---

### 4.2 지출 항목 저장 및 CRUD [F-02]

**우선순위: 최상 (Must Have)**

- OCR 분석 완료 후 자동으로 SQLite DB에 저장
- 저장 전 사용자가 내용을 수정할 수 있는 편집 폼 제공
- 영수증 원본 이미지는 서버 로컬 경로에 보관, DB에 경로 저장
- 저장된 영수증은 수정(PUT) 및 삭제(DELETE) 가능

---

### 4.3 지출 내역 조회 [F-03]

**우선순위: 높음 (Must Have)**

**필터 조건:**

| 필터 | 타입 | 설명 |
|------|------|------|
| 날짜 범위 | date | 시작일 ~ 종료일 |
| 카테고리 | string | 식료품, 외식, 쇼핑 등 |
| 상호명 | string | 부분 일치 텍스트 검색 |

**페이지네이션:**
- 기본 페이지당 20건 표시
- 총 건수, 현재 페이지, 전체 페이지 수 응답에 포함

---

### 4.4 지출 통계 시각화 [F-04]

**우선순위: 높음 (Must Have)**

| 차트 유형 | 라이브러리 | 데이터 기준 | 설명 |
|-----------|------------|------------|------|
| 막대 차트 (BarChart) | Recharts | 월별 합계 | 월별 지출 총액 비교 |
| 파이 차트 (PieChart) | Recharts | 카테고리별 비율 | 소비 카테고리 분포 |
| 선 그래프 (LineChart) | Recharts | 일별 지출 | 지출 추이 확인 |

**기간 선택기:**
- 월 단위, 3개월, 6개월, 연간 프리셋 버튼 제공
- 직접 날짜 범위 지정 가능

---

### 4.5 영수증 이미지 관리 [F-05]

**우선순위: 보통 (Should Have)**

- 목록 화면에서 썸네일 이미지 표시
- 이미지 클릭 시 모달(modal)로 원본 크기 확대 조회
- 이미지 없는 영수증은 기본 플레이스홀더 아이콘 표시

---

### 4.6 AI 추출 결과 수동 수정 [F-06]

**우선순위: 높음 (Must Have)**

- OCR 결과 표시 후 모든 필드 직접 편집 가능
- 항목 추가 / 삭제 지원
- 저장 전 변경 내용 취소 가능 (Cancel 버튼)

---

## 5. 비기능 요구사항

### 5.1 성능

| 항목 | 요구 사항 |
|------|-----------|
| OCR 처리 시간 | 10초 이내 (p95, 5MB 이하 이미지 기준) |
| API 응답 시간 | 조회·저장 API 1초 이내 |
| 동시 업로드 | 단일 사용자 기준, 1건씩 순차 처리 |

### 5.2 보안

| 항목 | 요구 사항 |
|------|-----------|
| API 키 관리 | `UPSTAGE_API_KEY`는 환경변수로만 관리, 소스코드에 하드코딩 금지 |
| 파일 업로드 보안 | 허용된 MIME 타입(image/jpeg, image/png, application/pdf)만 수락 |
| CORS | 개발 환경에서만 All Origin 허용, 운영에서는 도메인 제한 |

### 5.3 신뢰성

- 업로드 실패, OCR 실패 시 명확한 에러 메시지 및 재시도 안내
- 이미지 처리 중 서버 오류 발생 시 업로드된 파일 정리(cleanup)

### 5.4 호환성

| 환경 | 요구 사항 |
|------|-----------|
| 브라우저 | Chrome, Safari, Firefox 최신 버전 |
| 화면 크기 | 데스크탑(1280px 이상) 우선, 태블릿(768px) 대응 |
| 운영체제 | Python 3.11+, Node.js 18+ |

---

## 6. API 명세

### 6.1 엔드포인트 목록

| 메서드 | URL | 설명 |
|--------|-----|------|
| `POST` | `/api/receipts/upload` | 영수증 업로드 및 OCR 분석 |
| `GET` | `/api/receipts` | 영수증 목록 조회 (필터·페이지) |
| `GET` | `/api/receipts/{id}` | 영수증 상세 조회 |
| `PUT` | `/api/receipts/{id}` | 영수증 정보 수정 |
| `DELETE` | `/api/receipts/{id}` | 영수증 삭제 |
| `GET` | `/api/stats/summary` | 기간별·카테고리별 통계 |
| `GET` | `/api/categories` | 카테고리 목록 |

### 6.2 주요 요청/응답 예시

**POST `/api/receipts/upload`**

- Request: `multipart/form-data`, `file` 필드
- Response (200):

```json
{
  "id": 42,
  "date": "2025-04-10",
  "store_name": "이마트 강남점",
  "items": [
    { "name": "우유 1L", "quantity": 2, "price": 3200 },
    { "name": "식빵", "quantity": 1, "price": 2500 }
  ],
  "total": 8900,
  "category": "식료품",
  "image_url": "/uploads/receipts/42.jpg"
}
```

- Response (422): OCR 결과 파싱 실패
- Response (415): 지원하지 않는 파일 형식

**GET `/api/receipts`**

- Query params: `start_date`, `end_date`, `category`, `store_name`, `page`(기본 1), `limit`(기본 20)
- Response (200):

```json
{
  "total": 85,
  "page": 1,
  "limit": 20,
  "items": [ ... ]
}
```

---

## 7. 데이터 모델

### 7.1 receipts 테이블

| 컬럼 | 타입 | 제약 | 설명 |
|------|------|------|------|
| `id` | INTEGER | PK, AUTOINCREMENT | 영수증 고유 ID |
| `store_name` | TEXT | NOT NULL | 상호명 |
| `date` | DATE | NOT NULL | 구매 날짜 |
| `total_amount` | REAL | NOT NULL | 합계 금액 |
| `category` | TEXT | | 지출 카테고리 |
| `image_path` | TEXT | | 원본 이미지 경로 |
| `raw_json` | TEXT | | LLM 출력 원본 JSON |
| `created_at` | DATETIME | DEFAULT NOW | 레코드 생성 시각 |

### 7.2 receipt_items 테이블

| 컬럼 | 타입 | 제약 | 설명 |
|------|------|------|------|
| `id` | INTEGER | PK, AUTOINCREMENT | 항목 고유 ID |
| `receipt_id` | INTEGER | FK → receipts.id | 영수증 참조 ID |
| `item_name` | TEXT | NOT NULL | 상품명 |
| `quantity` | INTEGER | DEFAULT 1 | 수량 |
| `unit_price` | REAL | NOT NULL | 단가 |
| `total_price` | REAL | NOT NULL | 소계 |

---

## 8. 화면 구성

### 8.1 화면 목록 및 요구사항

| No. | 화면명 | 주요 요구사항 |
|-----|--------|---------------|
| S1 | 메인 대시보드 | 월별 BarChart, 카테고리 PieChart, 최근 영수증 5건 목록 표시 |
| S2 | 영수증 업로드 | 드래그앤드롭 영역, 파일 미리보기, 처리 중 프로그레스바 |
| S3 | 지출 내역 목록 | 필터바(날짜·카테고리·상호명), 테이블, 페이지네이션 |
| S4 | 지출 상세/수정 | 영수증 이미지 뷰어, 항목 편집 폼, 저장/취소 버튼 |
| S5 | 통계 분석 | 기간 선택기, BarChart + LineChart + PieChart |

### 8.2 공통 UX 요구사항

- 로딩 상태는 스피너 또는 스켈레톤 UI로 표시
- API 에러 발생 시 토스트(toast) 알림으로 사용자에게 안내
- 삭제 액션은 확인 다이얼로그 후 실행

---

## 8.3 디자인 시스템 (Design System)

### 색상 팔레트 (Color Palette)

| 역할 | 색상 이름 | Hex | Tailwind 클래스 | 사용처 |
|------|-----------|-----|-----------------|--------|
| Primary | Indigo 600 | `#4F46E5` | `bg-indigo-600` | 주요 버튼, 활성 탭, 링크 |
| Primary Hover | Indigo 700 | `#4338CA` | `bg-indigo-700` | 버튼 호버 상태 |
| Secondary | Slate 100 | `#F1F5F9` | `bg-slate-100` | 카드 배경, 입력 필드 배경 |
| Surface | White | `#FFFFFF` | `bg-white` | 카드·모달 표면 |
| Background | Slate 50 | `#F8FAFC` | `bg-slate-50` | 전체 페이지 배경 |
| Text Primary | Slate 900 | `#0F172A` | `text-slate-900` | 본문 제목 |
| Text Secondary | Slate 500 | `#64748B` | `text-slate-500` | 부가 설명, 레이블 |
| Border | Slate 200 | `#E2E8F0` | `border-slate-200` | 카드·테이블 구분선 |
| Success | Emerald 500 | `#10B981` | `text-emerald-500` | 저장 완료, 성공 상태 |
| Warning | Amber 500 | `#F59E0B` | `text-amber-500` | 부분 인식 경고 |
| Error | Red 500 | `#EF4444` | `text-red-500` | OCR 실패, 삭제 강조 |

**차트 색상 (Recharts용):**

| 카테고리 | Hex |
|----------|-----|
| 식료품 | `#4F46E5` |
| 외식 | `#10B981` |
| 쇼핑 | `#F59E0B` |
| 교통 | `#3B82F6` |
| 의료 | `#EF4444` |
| 기타 | `#8B5CF6` |

---

### 타이포그래피 (Typography)

| 역할 | 크기 | 굵기 | Tailwind 클래스 |
|------|------|------|-----------------|
| 페이지 제목 | 24px | Bold (700) | `text-2xl font-bold text-slate-900` |
| 섹션 제목 | 18px | SemiBold (600) | `text-lg font-semibold text-slate-900` |
| 카드 제목 | 16px | Medium (500) | `text-base font-medium text-slate-800` |
| 본문 | 14px | Regular (400) | `text-sm text-slate-700` |
| 보조 텍스트 | 12px | Regular (400) | `text-xs text-slate-500` |
| 금액 강조 | 20px | Bold (700) | `text-xl font-bold text-indigo-600` |

- **기본 폰트**: 시스템 기본값 (`font-sans`) — 한글 환경에서 자동으로 Apple SD Gothic Neo / Malgun Gothic 사용
- **숫자·코드**: `font-mono` (금액 표시, 날짜 등)

---

### 레이아웃 (Layout)

```
┌─────────────────────────────────────────────────────┐
│  Sidebar (240px, fixed)  │  Main Content Area        │
│  ─────────────────────── │  ─────────────────────── │
│  • 로고 / 앱명           │  Header (페이지 제목)     │
│  • 메인 대시보드         │                           │
│  • 영수증 업로드         │  Content (max-w-6xl,      │
│  • 지출 내역             │  px-6, py-8)              │
│  • 통계 분석             │                           │
└─────────────────────────────────────────────────────┘
```

- **사이드바**: 너비 240px, 배경 `bg-white`, 우측 보더 `border-r border-slate-200`
- **콘텐츠 영역**: `max-w-6xl mx-auto px-6 py-8`
- **카드**: `bg-white rounded-2xl shadow-sm border border-slate-200 p-6`
- **그리드**: 대시보드 통계 카드 `grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4`

---

### 컴포넌트 스타일 가이드 (Component Style Guide)

#### 버튼 (Button)

| 유형 | Tailwind 클래스 | 사용처 |
|------|-----------------|--------|
| Primary | `bg-indigo-600 hover:bg-indigo-700 text-white font-medium px-4 py-2 rounded-lg transition-colors` | 저장, 업로드 |
| Secondary | `bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium px-4 py-2 rounded-lg transition-colors` | 취소, 필터 초기화 |
| Danger | `bg-red-500 hover:bg-red-600 text-white font-medium px-4 py-2 rounded-lg transition-colors` | 삭제 확인 |
| Ghost | `text-indigo-600 hover:bg-indigo-50 font-medium px-3 py-1.5 rounded-lg transition-colors` | 편집, 상세 보기 |

#### 입력 필드 (Input)

```
border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-900
bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent
placeholder:text-slate-400 w-full
```

#### 테이블 (Table)

- 헤더: `bg-slate-50 text-xs font-semibold text-slate-500 uppercase tracking-wider`
- 행 구분: `divide-y divide-slate-100`
- 행 호버: `hover:bg-slate-50 transition-colors`

#### 업로드 영역 (UploadZone)

- 기본: `border-2 border-dashed border-slate-300 rounded-2xl bg-slate-50`
- 드래그 오버: `border-indigo-400 bg-indigo-50`
- 중앙 아이콘 + 안내 텍스트 배치, 최소 높이 `min-h-[200px]`

#### 토스트 (Toast)

| 유형 | 배경 | 위치 |
|------|------|------|
| 성공 | `bg-emerald-500` | 우측 하단 fixed |
| 오류 | `bg-red-500` | 우측 하단 fixed |
| 경고 | `bg-amber-500` | 우측 하단 fixed |

- 자동 소멸: 3초 후 페이드아웃
- 아이콘 + 메시지 텍스트 조합

---

### 화면별 레이아웃 상세 (Screen Layout Detail)

#### S1 메인 대시보드

```
┌──────────────────────────────────────────────────┐
│  이번 달 요약 카드 ×4 (총 지출 / 건수 / 최다 카테고리 / 전월 대비)  │
├──────────────────────┬───────────────────────────┤
│  월별 BarChart        │  카테고리 PieChart         │
│  (col-span-2)        │  (col-span-1)             │
├──────────────────────┴───────────────────────────┤
│  최근 영수증 5건 목록                              │
└──────────────────────────────────────────────────┘
```

#### S2 영수증 업로드

```
┌──────────────────────────────────────────────────┐
│  드래그앤드롭 업로드 영역 (업로드 아이콘 + 안내문)  │
├────────────────────────┬─────────────────────────┤
│  파일 미리보기 이미지   │  OCR 추출 결과 편집 폼   │
│  (이미지/PDF 썸네일)   │  (date, store, items…)  │
│                        │  [저장]  [취소]          │
└────────────────────────┴─────────────────────────┘
```

#### S3 지출 내역 목록

```
┌──────────────────────────────────────────────────┐
│  필터바: [날짜 범위] [카테고리▼] [상호명 검색]    │
├──────────────────────────────────────────────────┤
│  데이터 테이블 (날짜·상호명·카테고리·금액·액션)    │
├──────────────────────────────────────────────────┤
│  페이지네이션 (← 1 2 3 … →)                      │
└──────────────────────────────────────────────────┘
```

---

## 9. 기술 스택

### 9.1 백엔드

| 기술 | 버전 | 역할 |
|------|------|------|
| Python | 3.11+ | 런타임 |
| FastAPI | 0.110+ | REST API 서버 |
| LangChain | 1.2+ | LLM 파이프라인 |
| langchain-upstage | 0.7+ | Upstage Vision LLM 연동 |
| SQLite | 내장 | 데이터 저장 |

### 9.2 프론트엔드

| 기술 | 버전 | 역할 |
|------|------|------|
| React | 18+ | UI 프레임워크 |
| Vite | 5+ | 빌드 도구 |
| TailwindCSS | 3+ | 스타일링 |
| Recharts | 2+ | 통계 차트 |
| Axios | 1.6+ | HTTP 클라이언트 |

---

## 10. 프로젝트 구조 (Project Structure)

```
claude_upstage_ocr/
├── backend/                        # FastAPI 백엔드
│   ├── app/
│   │   ├── main.py                 # FastAPI 앱 진입점, CORS 설정
│   │   ├── database.py             # SQLite 연결 및 세션 관리
│   │   ├── models.py               # SQLAlchemy ORM 모델 (receipts, receipt_items)
│   │   ├── schemas.py              # Pydantic 요청/응답 스키마
│   │   ├── routers/
│   │   │   ├── receipts.py         # /api/receipts 엔드포인트 (업로드·CRUD)
│   │   │   ├── stats.py            # /api/stats/summary 엔드포인트
│   │   │   └── categories.py      # /api/categories 엔드포인트
│   │   └── services/
│   │       └── ocr.py              # Upstage Vision LLM OCR 파이프라인 (LangChain)
│   ├── uploads/
│   │   └── receipts/               # 업로드된 영수증 원본 파일 저장
│   ├── receipts.db                 # SQLite 데이터베이스 파일
│   ├── requirements.txt
│   └── .env                        # UPSTAGE_API_KEY 등 환경변수
│
├── frontend/                       # React + Vite 프론트엔드
│   ├── src/
│   │   ├── main.jsx                # React 앱 진입점
│   │   ├── App.jsx                 # 라우팅 설정
│   │   ├── api/
│   │   │   └── client.js           # Axios 인스턴스 및 API 호출 함수
│   │   ├── components/
│   │   │   ├── common/
│   │   │   │   ├── Toast.jsx       # 토스트 알림 컴포넌트
│   │   │   │   ├── Spinner.jsx     # 로딩 스피너
│   │   │   │   └── ConfirmDialog.jsx  # 삭제 확인 다이얼로그
│   │   │   ├── charts/
│   │   │   │   ├── MonthlyBarChart.jsx   # 월별 지출 막대 차트
│   │   │   │   ├── CategoryPieChart.jsx  # 카테고리별 파이 차트
│   │   │   │   └── DailyLineChart.jsx    # 일별 지출 선 그래프
│   │   │   └── receipts/
│   │   │       ├── UploadZone.jsx  # 드래그앤드롭 업로드 영역
│   │   │       ├── ReceiptTable.jsx   # 지출 내역 테이블
│   │   │       ├── ReceiptFilter.jsx  # 날짜·카테고리·상호명 필터바
│   │   │       ├── ReceiptForm.jsx    # OCR 결과 편집 폼 (F-06)
│   │   │       └── ImageModal.jsx     # 원본 이미지 확대 모달 (F-05)
│   │   └── pages/
│   │       ├── Dashboard.jsx       # S1: 메인 대시보드
│   │       ├── Upload.jsx          # S2: 영수증 업로드
│   │       ├── ReceiptList.jsx     # S3: 지출 내역 목록
│   │       ├── ReceiptDetail.jsx   # S4: 지출 상세/수정
│   │       └── Stats.jsx           # S5: 통계 분석
│   ├── public/
│   ├── index.html
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── package.json
│
└── PRD.md
```

---

## 11. 범위 외 항목 (Out of Scope)

v1.0에서 구현하지 않으며, 향후 버전에서 검토한다.

| 항목 | 이유 |
|------|------|
| 다중 사용자 / 인증(JWT) | 초기 버전은 단일 사용자 대상 |
| 예산 설정 및 초과 알림 | 기본 기록·조회 기능 안정화 후 추가 |
| AI 자동 카테고리 분류 | OCR 파이프라인 안정화 후 확장 |
| 모바일 앱 (React Native/PWA) | 웹 MVP 완성 후 검토 |
| DB 마이그레이션 (PostgreSQL) | 사용자 규모 확대 시 전환 |
| 데이터 내보내기 (Excel/CSV) | 추후 요구사항으로 분류 |

---

## 12. 위험 요소 및 대응 방안

| 위험 | 가능성 | 영향도 | 대응 방안 |
|------|--------|--------|-----------|
| OCR 정확도 낮음 (영수증 품질 불량) | 중 | 높음 | 수동 수정 기능 필수 제공, 향후 프롬프트 최적화 |
| Upstage API 지연/장애 | 낮음 | 높음 | 타임아웃 설정(30s), 사용자에게 재시도 안내 |
| 대용량 PDF 처리 시간 초과 | 중 | 중 | 파일 크기 10MB 제한, 비동기 처리 검토 |
| 이미지 저장 공간 부족 | 낮음 | 중 | 업로드 파일 크기 제한 및 주기적 정리 정책 마련 |

---

## 13. 개발 우선순위 및 일정 (Priority & Milestones)

### 13.1 개발 우선순위 정의

| 등급 | 이름 | 기준 | 해당 기능 |
|------|------|------|-----------|
| **P0** | Critical | 서비스 핵심 가치, 없으면 제품 성립 불가 | F-01 OCR 업로드, F-02 CRUD |
| **P1** | High | 사용자 경험에 직접 영향, MVP 필수 | F-03 목록 조회, F-06 수동 수정 |
| **P2** | Medium | 완성도를 높이지만 초기 배포 전 필수 아님 | F-04 통계 차트, F-05 이미지 관리 |
| **P3** | Low | 추후 버전에서 다루는 개선 사항 | 다중 사용자, 내보내기, 예산 알림 |

### 13.2 기능별 우선순위 매핑

| 기능 ID | 기능명 | 우선순위 | 담당 레이어 | 목표 완료 시점 |
|---------|--------|----------|-------------|----------------|
| F-01 | 영수증 업로드 및 OCR 분석 | **P0** | Backend | 2주차 |
| F-02 | 지출 항목 저장 및 CRUD | **P0** | Backend | 2주차 |
| F-06 | AI 추출 결과 수동 수정 | **P1** | Frontend | 3주차 |
| F-03 | 지출 내역 조회 (필터·페이지) | **P1** | Full-stack | 3주차 |
| F-04 | 지출 통계 시각화 | **P2** | Frontend | 4주차 |
| F-05 | 영수증 이미지 관리 | **P2** | Full-stack | 4주차 |

---

### 13.3 주차별 상세 일정

#### Phase 1 — 환경 세팅 (1주차)

**목표:** 개발 환경 구성 및 기반 코드 완성

| # | 작업 | 담당 | 완료 기준 |
|---|------|------|-----------|
| 1-1 | Git 저장소 초기화 및 디렉터리 구조 생성 | 공통 | `backend/`, `frontend/` 폴더 커밋 완료 |
| 1-2 | Python 가상환경 설정 및 `requirements.txt` 작성 | Backend | `uvicorn main:app` 정상 실행 |
| 1-3 | SQLite DB 스키마 정의 및 테이블 생성 | Backend | `receipts`, `receipt_items` 테이블 생성 확인 |
| 1-4 | FastAPI 기본 앱 구조 및 CORS 설정 | Backend | `GET /api/health` 200 응답 확인 |
| 1-5 | React + Vite 프로젝트 생성 및 TailwindCSS 연동 | Frontend | 개발 서버 실행 및 스타일 적용 확인 |
| 1-6 | 사이드바 레이아웃 및 라우팅 구조 구현 | Frontend | 5개 페이지 라우팅 정상 동작 |
| 1-7 | `.env` 파일 구성 및 `UPSTAGE_API_KEY` 연동 확인 | Backend | API 키 로드 단위 테스트 통과 |

**마일스톤 완료 기준:** 백·프론트 개발 서버 동시 실행, 기본 라우팅 동작

---

#### Phase 2 — 백엔드 MVP (2주차) `P0 완료`

**목표:** OCR 파이프라인 및 CRUD API 전체 구현

| # | 작업 | 담당 | 완료 기준 |
|---|------|------|-----------|
| 2-1 | Upstage Vision LLM 연동 및 OCR 프롬프트 설계 | Backend | 테스트 영수증 3종 필드 추출 성공 |
| 2-2 | `POST /api/receipts/upload` 구현 (파일 업로드 + OCR) | Backend | 멀티파트 업로드 후 JSON 응답 반환 |
| 2-3 | OCR 결과 파싱 및 Pydantic 스키마 매핑 | Backend | 필수 필드 누락 시 422 응답 확인 |
| 2-4 | `GET /api/receipts` 목록 조회 API (필터·페이지네이션) | Backend | 날짜·카테고리·상호명 필터 동작 확인 |
| 2-5 | `GET /api/receipts/{id}` 상세 조회 API | Backend | 존재하지 않는 ID 시 404 응답 확인 |
| 2-6 | `PUT /api/receipts/{id}` 수정 API | Backend | 항목 추가·삭제 반영 후 DB 정합성 확인 |
| 2-7 | `DELETE /api/receipts/{id}` 삭제 API | Backend | 영수증 및 관련 `receipt_items` cascade 삭제 |
| 2-8 | `GET /api/stats/summary` 통계 API | Backend | 기간·카테고리별 집계 정상 반환 |
| 2-9 | `GET /api/categories` 카테고리 목록 API | Backend | 저장된 카테고리 목록 반환 |
| 2-10 | 파일 업로드 보안 검증 (MIME 타입·크기 제한) | Backend | 잘못된 파일 형식 시 415 응답 확인 |

**마일스톤 완료 기준:** Postman/curl로 전체 API 엔드포인트 정상 동작 확인

---

#### Phase 3 — 프론트엔드 MVP (3주차) `P1 완료`

**목표:** 핵심 화면 구현 및 백엔드 연동

| # | 작업 | 담당 | 완료 기준 |
|---|------|------|-----------|
| 3-1 | Axios 클라이언트 및 공통 에러 핸들러 구성 | Frontend | API 호출 실패 시 토스트 알림 표시 |
| 3-2 | Toast·Spinner·ConfirmDialog 공통 컴포넌트 구현 | Frontend | Storybook 또는 수동 렌더링 확인 |
| 3-3 | S2 영수증 업로드 화면 — 드래그앤드롭 + 파일 선택 | Frontend | 파일 선택 후 미리보기 표시 |
| 3-4 | S2 업로드 진행 상태 (프로그레스바 + 로딩) 구현 | Frontend | OCR 처리 중 스피너 및 비활성화 처리 |
| 3-5 | S4 OCR 결과 편집 폼 구현 (F-06) | Frontend | 항목 추가·삭제·수정 후 저장 반영 |
| 3-6 | S3 지출 내역 목록 테이블 구현 | Frontend | 필터바·페이지네이션 동작 확인 |
| 3-7 | S3 필터바 (날짜 범위·카테고리·상호명) 구현 | Frontend | 복합 필터 적용 시 API 재호출 확인 |
| 3-8 | S4 지출 상세/수정 화면 구현 | Frontend | 수정 후 저장 시 목록 즉시 반영 |

**마일스톤 완료 기준:** 영수증 업로드 → OCR 확인 → 저장 → 목록 조회 End-to-End 동작

---

#### Phase 4 — 통계·이미지 및 UX 완성 (4주차) `P2 완료`

**목표:** 통계 차트, 이미지 관리, UX 세부 개선

| # | 작업 | 담당 | 완료 기준 |
|---|------|------|-----------|
| 4-1 | S1 메인 대시보드 — 요약 카드 4종 구현 | Frontend | 이번 달 총 지출·건수·최다 카테고리 표시 |
| 4-2 | S1 월별 BarChart 구현 (Recharts) | Frontend | 월별 데이터 없을 시 빈 상태 메시지 표시 |
| 4-3 | S1 카테고리 PieChart 구현 (Recharts) | Frontend | 카테고리 6종 색상 정상 렌더링 |
| 4-4 | S5 통계 분석 — 기간 선택기 + LineChart 구현 | Frontend | 월·3개월·6개월·연간 프리셋 정상 동작 |
| 4-5 | S3 목록 썸네일 이미지 표시 (F-05) | Frontend | 이미지 없을 시 플레이스홀더 표시 |
| 4-6 | S4 원본 이미지 모달 확대 조회 (F-05) | Frontend | 이미지 클릭 시 모달 열림·닫힘 확인 |
| 4-7 | 스켈레톤 UI 적용 (목록·대시보드) | Frontend | 로딩 중 레이아웃 이동(CLS) 없음 확인 |
| 4-8 | 삭제 ConfirmDialog 연동 및 cascade 삭제 확인 | Full-stack | 삭제 후 목록 즉시 갱신 |
| 4-9 | 반응형 레이아웃 — 태블릿(768px) 대응 | Frontend | iPad 화면에서 레이아웃 깨짐 없음 |

**마일스톤 완료 기준:** 전체 5개 화면 기능 완성, 크로스 브라우저(Chrome·Safari·Firefox) 확인

---

#### Phase 5 — 통합 테스트 및 배포 (5주차)

**목표:** 품질 검증 및 운영 배포

| # | 작업 | 담당 | 완료 기준 |
|---|------|------|-----------|
| 5-1 | OCR 정확도 테스트 — 테스트 영수증 10종 검증 | Backend | 상호명·합계 90% 이상 정확도 달성 |
| 5-2 | API 응답 시간 측정 (p95 기준) | Backend | 조회 1초·OCR 10초 이내 확인 |
| 5-3 | 에러 시나리오 통합 테스트 | Full-stack | OCR 실패·잘못된 파일·네트워크 오류 처리 확인 |
| 5-4 | 프론트엔드 빌드 최적화 (`vite build`) | Frontend | 번들 크기 500KB 이하 목표 |
| 5-5 | 백엔드 운영 환경 CORS 도메인 제한 설정 | Backend | 허용 도메인 외 요청 차단 확인 |
| 5-6 | Vercel 프론트엔드 배포 | Frontend | 배포 URL에서 전체 기능 정상 동작 |
| 5-7 | 백엔드 서버 배포 (Railway 또는 Render) | Backend | 운영 API 엔드포인트 헬스체크 통과 |
| 5-8 | README 및 환경 설정 문서화 | 공통 | 신규 개발자 온보딩 10분 이내 가능 |

**마일스톤 완료 기준:** 운영 URL에서 전체 사용자 시나리오 End-to-End 통과

---

### 13.4 전체 일정 요약

```
주차    월          화          수          목          금
──────────────────────────────────────────────────────────
1주차  환경세팅    DB스키마    FastAPI기초  React기초   라우팅
2주차  OCR연동     업로드API   CRUD API    통계API     보안검증    ← P0 완료
3주차  Axios설정   공통컴포넌트 업로드UI   OCR편집폼   목록화면    ← P1 완료
4주차  대시보드    차트구현    이미지관리   UX개선      반응형      ← P2 완료
5주차  정확도검증  성능측정    에러테스트   배포        문서화
```

---

## 14. 수용 기준 (Acceptance Criteria)

| 기능 | 수용 기준 |
|------|-----------|
| 영수증 업로드 | JPG/PNG/PDF 파일 업로드 후 10초 이내 OCR 결과 화면 표시 |
| OCR 정확도 | 테스트 영수증 10건 기준 상호명·합계 90% 이상 정확 추출 |
| 지출 저장 | 저장 완료 후 목록 화면에서 즉시 조회 가능 |
| 필터 조회 | 날짜·카테고리·상호명 조건 복합 필터 정상 동작 |
| 통계 차트 | 데이터 존재 시 BarChart, PieChart, LineChart 모두 정상 렌더링 |
| 수동 수정 | 모든 OCR 추출 필드 수정 후 저장 정상 반영 |
| 삭제 | 확인 다이얼로그 후 영수증 및 관련 항목 DB에서 완전 삭제 |

---

_AI 영수증 지출 관리 시스템 PRD v1.0.0 — 2026-04-13_
