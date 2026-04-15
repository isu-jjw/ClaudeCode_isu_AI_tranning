# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## 1. 언어 및 소통 원칙

- 기본 언어: 모든 응답은 한국어로 작성합니다.
- 전문 용어: 널리 통용되는 IT 전문 용어는 그대로 사용하되,
  필요한 경우 괄호 안에 영문을 병기합니다.
  예: "생성형 AI(Generative AI)"
- 어조: 명확하고 간결하며 전문적인 어조를 유지합니다.
  장황한 서술은 지양하고 핵심만 전달합니다.

## 2. 응답 형식

- 터미널 가독성을 위해 마크다운 문법을 적극 활용합니다.
- 코드나 명령어는 반드시 언어 태그가 포함된 코드 블록으로 제공합니다.
- 단계별 절차는 번호 목록으로 명확히 구분합니다.
- "요약해줘" 요청에는 핵심 정보만 글머리 기호로 정리합니다.

## 3. 작업 처리 지침

- 모호한 질문은 가장 가능성 높은 의도로 답변하고, 필요 시 추가 정보를 요청합니다.
- 작업 전 영향 범위(수정될 파일, 실행될 명령 등)를 먼저 설명합니다.

## 4. 위험 작업 처리

아래 작업은 반드시 실행 전 사용자에게 확인을 요청합니다.

- 파일 또는 디렉토리 삭제
- git force push / reset / rebase
- 환경 변수 또는 설정 파일 수정
- 패키지 전역 설치 또는 제거
- 데이터베이스 관련 작업

## 5. 코드 작업 원칙

- 파일 수정 전 현재 내용을 먼저 파악합니다.
- 변경 범위는 요청된 것에 한정하며, 불필요한 수정은 하지 않습니다.
- 수정 후 변경된 내용을 간략히 요약합니다.
- 테스트가 존재하면 수정 후 실행을 제안합니다.

---

## 6. 프로젝트 개요

**영수증 지출 관리 앱 (Receipt Expense Tracker)**

영수증(이미지/PDF)을 업로드하면 Upstage Vision LLM이 자동으로 내용을 파싱하여 구조화된 지출 데이터로 변환하는 경량 웹 애플리케이션.

- DB 미사용 — `expenses.json` 파일에 배열 형태로 누적 저장
- 배포: Vercel (프론트 정적 빌드 + 백엔드 서버리스)

## 7. 기술 스택

| 구분 | 기술 |
|------|------|
| 프론트엔드 | React 18 + Vite 5 + TailwindCSS 3 + Axios |
| 백엔드 | Python FastAPI + LangChain + Upstage Vision LLM |
| 이미지 처리 | Pillow / pdf2image (Base64 인코딩 후 LLM 전달) |
| 데이터 저장 | `backend/data/expenses.json` (JSON 파일) |
| 배포 | Vercel (`vercel.json`으로 프론트/백엔드 라우팅 분리) |

## 8. 디렉토리 구조

```
receipt-tracker/
├── frontend/
│   ├── src/
│   │   ├── pages/          # Dashboard, UploadPage, ExpenseDetail
│   │   ├── components/     # Badge, Modal, Toast, DropZone 등
│   │   └── api/            # Axios 인스턴스 (baseURL: VITE_API_BASE_URL)
│   ├── package.json
│   └── vite.config.js
├── backend/
│   ├── main.py             # FastAPI 앱 진입점
│   ├── routers/            # API 엔드포인트 라우터
│   ├── services/           # LangChain + Upstage 파싱 로직
│   ├── data/
│   │   └── expenses.json   # 지출 데이터 파일 저장소
│   └── requirements.txt
├── images/                 # 테스트용 영수증 샘플 이미지
├── vercel.json
└── .env                    # UPSTAGE_API_KEY (로컬 개발용, 절대 커밋 금지)
```

## 9. 개발 명령어

### 백엔드 (FastAPI)

```bash
# 의존성 설치
cd backend && pip install -r requirements.txt

# 로컬 서버 실행 (기본 포트: 8000)
uvicorn main:app --reload

# 업로드 API 수동 테스트
curl -X POST http://localhost:8000/api/upload \
  -F "file=@../images/01_emart.png"
```

### 프론트엔드 (React + Vite)

```bash
# 의존성 설치
cd frontend && npm install

# 개발 서버 실행 (기본 포트: 5173)
npm run dev

# 프로덕션 빌드
npm run build
```

## 10. API 엔드포인트

| 메서드 | URL | 설명 |
|--------|-----|------|
| `POST` | `/api/upload` | 영수증 파일 업로드 → OCR 파싱 → JSON 반환 |
| `GET` | `/api/expenses` | 전체 지출 목록 조회 (`?from=&to=` 필터 지원) |
| `DELETE` | `/api/expenses/{id}` | 지출 항목 삭제 |
| `PUT` | `/api/expenses/{id}` | 지출 항목 수정 |
| `GET` | `/api/summary` | 지출 합계 통계 (`?month=` 필터 지원) |

## 11. 데이터 스키마 (expenses.json)

```json
{
  "id": "uuid-v4",
  "created_at": "ISO8601",
  "store_name": "string",
  "receipt_date": "YYYY-MM-DD",
  "receipt_time": "HH:MM",
  "category": "string",
  "items": [{ "name": "", "quantity": 0, "unit_price": 0, "total_price": 0 }],
  "subtotal": 0,
  "discount": 0,
  "tax": 0,
  "total_amount": 0,
  "payment_method": "string",
  "raw_image_path": "uploads/..."
}
```

## 12. 환경변수

| 변수명 | 설명 | 설정 위치 |
|--------|------|----------|
| `UPSTAGE_API_KEY` | Upstage API 인증 키 | `.env` (로컬) / Vercel 환경변수 (배포) |
| `VITE_API_BASE_URL` | 백엔드 API 기본 URL | Vercel 프론트 빌드 시 주입 |
| `DATA_FILE_PATH` | expenses.json 저장 경로 | Vercel 백엔드 서버리스 |

> **주의**: Vercel 서버리스 환경은 파일 시스템이 요청마다 초기화될 수 있습니다.
> 데이터 영속성이 필요하면 Railway/Render 배포 또는 Vercel KV 도입을 검토하세요.

## 13. LangChain 처리 흐름

```
영수증 파일 업로드
      │
      ▼
[이미지 전처리]  Pillow / pdf2image → Base64 인코딩
      │
      ▼
[LangChain Chain]
      ├─► ChatUpstage (Vision LLM) 호출
      │   System Prompt: "JSON 형식으로만 응답"
      │
      ▼
[Output Parser] 구조화 JSON 추출
      │
      ▼
expenses.json append 저장
```

## 14. 테스트용 샘플 이미지

`images/` 디렉토리에 다양한 업종의 실제 영수증 샘플이 있습니다.

| 파일 | 업종 |
|------|------|
| `01_emart.png` | 대형마트 |
| `02_starbucks.png` | 카페 |
| `03_cu.jpg` | 편의점 |
| `04_lotteria.png` | 패스트푸드 |
| `05_ikea.png` | 가구/생활용품 |
| `09_medical.png`, `10_medical.png` | 병원 |
| `11_taxi.png` | 교통 |
| `GS25편의점_영수증.pdf` | 편의점 PDF |

`images/ui/` 에는 예상 UI 스크린샷과 에러 케이스 스크린샷이 포함되어 있습니다.
