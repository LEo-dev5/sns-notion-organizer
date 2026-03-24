# SNS 글귀 → 노션 자동 정리 앱 기획서

> Claude Code 구현용 PRD (Product Requirements Document)  
> 작성일: 2026-02-27  
> 버전: v1.1 (분야 분류 + 노션 Integration 설정 가이드 추가)

---

## 1. 프로젝트 개요

### 목적
SNS에서 캡처한 자기개발 글귀 이미지를 드래그앤드롭으로 등록하면,  
OCR → AI 요약/태그 → 노션 DB 자동 저장까지 원클릭으로 처리하는 맥OS 데스크탑 앱

### 핵심 가치
- 캡처 → 저장 → 망각 사이클 탈출
- 수동 정리 없이 노션에 구조화된 형태로 자동 보관
- 나중에 태그/요약으로 빠르게 검색 가능

---

## 2. 기술 스택

| 항목 | 기술 | 선택 이유 |
|------|------|----------|
| 언어 | Python 3.11+ | 주력 언어 |
| UI 프레임워크 | PyQt6 | 기존 경험, 커스터마이징 자유도 |
| OCR | Apple Vision API (pyobjc) | 맥 내장, 무료, 한국어 정확도 높음 |
| AI 요약/태그 | Claude Haiku 3.5 API | 비용 최저, 요약 태그 작업에 충분 |
| 노션 연동 | Notion API (notion-client) | 공식 SDK |
| 환경변수 관리 | python-dotenv | API 키 보안 |
| 의존성 관리 | pip + requirements.txt | 표준 |

---

## 3. 보안 설계 (중요)

### 3.1 API 키 관리 원칙
- 모든 민감 정보는 `.env` 파일에만 저장
- `.env`는 반드시 `.gitignore`에 포함 → 깃허브에 절대 업로드 안 됨
- `.env.example` 파일을 제공 (키 값은 비워두고 키 이름만 공개)
- 코드 내 하드코딩 금지 (리뷰 체크리스트 포함)

### 3.2 .env 구조
```
# .env (절대 깃허브에 올리지 않음)
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxx
NOTION_API_KEY=secret_xxxxxxxxxxxx
NOTION_DATABASE_ID=xxxxxxxxxxxx
```

### 3.3 .env.example 구조
```
# .env.example (깃허브에 올려도 되는 템플릿)
ANTHROPIC_API_KEY=your_anthropic_api_key_here
NOTION_API_KEY=your_notion_integration_secret_here
NOTION_DATABASE_ID=your_notion_database_id_here
```

### 3.4 .gitignore 필수 항목
```
.env
*.env
__pycache__/
*.pyc
.DS_Store
```

---

## 4. 프로젝트 디렉토리 구조

```
sns-notion-organizer/
├── main.py                  # 앱 진입점
├── requirements.txt         # 의존성 목록
├── .env                     # 🔒 API 키 (gitignore 대상)
├── .env.example             # ✅ 키 이름만 있는 템플릿 (깃허브 공개)
├── .gitignore               # .env 등 제외 목록
├── README.md                # 설치/실행 가이드
│
├── ui/
│   ├── __init__.py
│   ├── main_window.py       # 메인 윈도우 (드래그앤드롭 + 진행상황)
│   └── drop_zone.py         # 드래그앤드롭 위젯
│
├── core/
│   ├── __init__.py
│   ├── ocr.py               # Apple Vision OCR 처리
│   ├── ai_processor.py      # Claude API 요약/태그 생성
│   └── notion_uploader.py   # Notion API 업로드
│
└── utils/
    ├── __init__.py
    └── config.py            # 환경변수 로드 및 검증
```

---

## 5. 노션 DB 구조

### DB 이름: `SNS 글귀 모음`

| 컬럼명 | 노션 타입 | 설명 |
|--------|----------|------|
| 제목(Title) | Title | AI가 생성한 한줄 제목 |
| 날짜 | Date | 등록일 (자동) |
| 분야 | Select | AI가 자동 분류 (아래 목록 참고) |
| 태그 | Multi-select | AI가 생성한 태그 (최대 5개) |
| 원문 텍스트 | Rich Text | Apple Vision OCR 결과 |
| 요약 | Rich Text | Claude AI 요약 (2~3문장) |

### 분야 분류 목록 (Select 옵션)
| 분야 | 색상 | 해당 내용 |
|------|------|----------|
| 취업 | 파란색 | 이직, 면접, 커리어, 직장생활 |
| 개발 | 초록색 | 프로그래밍, 기술, 학습법 |
| 투자 | 노란색 | 주식, 부동산, 재테크, 경제 |
| 자기계발 | 보라색 | 습관, 목표, 동기부여, 성장 |
| 관계 | 분홍색 | 인간관계, 소통, 리더십 |
| 건강 | 주황색 | 운동, 식단, 멘탈, 수면 |
| 기타 | 회색 | 위 분야에 해당 없는 내용 |

### 노션 DB 생성
- Claude Code 실행 시 `setup_notion.py` 스크립트로 자동 생성
- 생성된 DB ID를 `.env`에 자동 기록

---

## 6. 핵심 처리 플로우

```
[사용자] 이미지 드래그앤드롭 (1장 or 여러 장)
         ↓
[UI] 이미지 목록 큐에 추가, 진행상황 패널 표시
         ↓
[core/ocr.py] Apple Vision API로 텍스트 추출
         ↓ (텍스트 없으면 에러 표시 후 다음 이미지로)
[core/ai_processor.py] Claude Haiku API 호출
  - 입력: OCR 텍스트
  - 출력: { title, summary, category, tags[] }
  - category: 취업/개발/투자/자기계발/관계/건강/기타 중 1개 자동 선택         ↓
[core/notion_uploader.py] Notion DB에 1행 추가
  - 제목, 날짜(오늘), 태그, 원문, 요약 저장
         ↓
[UI] 해당 이미지 ✅ 완료 표시 + 노션 페이지 링크
         ↓
[다음 이미지 처리 반복]
```

---

## 7. UI 설계

### 메인 윈도우 레이아웃
```
┌─────────────────────────────────────┐
│        SNS 글귀 노션 정리기          │
├─────────────────────────────────────┤
│                                     │
│   ┌─────────────────────────────┐   │
│   │                             │   │
│   │   이미지를 여기에 드래그하세요  │   │
│   │         🖼️                  │   │
│   │   (여러 장 동시 가능)        │   │
│   │                             │   │
│   └─────────────────────────────┘   │
│                                     │
│  진행 상황                           │
│  ┌─────────────────────────────┐    │
│  │ 📄 image1.png  ✅ 완료      │    │
│  │ 📄 image2.png  ⏳ 처리중... │    │
│  │ 📄 image3.png  ⏸️ 대기중   │    │
│  └─────────────────────────────┘    │
│                                     │
│  [설정 ⚙️]              [초기화 🗑️]  │
└─────────────────────────────────────┘
```

### 상태 표시
| 상태 | 아이콘 | 색상 |
|------|--------|------|
| 대기중 | ⏸️ | 회색 |
| OCR 처리중 | 🔍 | 파란색 |
| AI 분석중 | 🤖 | 보라색 |
| 노션 저장중 | 📤 | 주황색 |
| 완료 | ✅ | 초록색 |
| 실패 | ❌ | 빨간색 |

---

## 8. Claude API 프롬프트 설계

```
시스템 프롬프트:
"당신은 SNS에서 캡처한 자기개발 글귀를 정리하는 도우미입니다.
주어진 텍스트를 분석하여 JSON 형식으로 응답하세요."

유저 프롬프트:
"다음 텍스트를 분석해주세요:

{ocr_text}

아래 JSON 형식으로만 응답하세요:
{
  \"title\": \"핵심 내용을 담은 한줄 제목 (15자 이내)\",
  \"summary\": \"2~3문장으로 요약한 핵심 내용\",
  \"category\": \"취업/개발/투자/자기계발/관계/건강/기타 중 가장 적합한 1개\",
  \"tags\": [\"태그1\", \"태그2\", \"태그3\"]  // 최대 5개, 한국어
}

category는 반드시 아래 7개 중 하나만 선택:
취업, 개발, 투자, 자기계발, 관계, 건강, 기타"
```

---

## 9. 비용 예상

| 항목 | 비용 |
|------|------|
| Apple Vision OCR | 무료 (맥 내장) |
| Claude Haiku 3.5 (이미지 1장) | 약 $0.001~0.002 |
| Claude Haiku 3.5 (월 100장) | 약 $0.1~0.2 (≈ 15~30원) |
| Notion API | 무료 |
| **합계** | **사실상 무료** |

---

## 10. 구현 순서 (Claude Code 작업 순서)

1. **프로젝트 초기화**
   - 디렉토리 생성, `.gitignore`, `.env.example`, `requirements.txt`

2. **보안 설정**
   - `utils/config.py` — `.env` 로드 및 필수 키 검증

3. **노션 DB 자동 생성**
   - `setup_notion.py` — DB 생성 후 ID를 `.env`에 자동 기록

4. **OCR 모듈**
   - `core/ocr.py` — Apple Vision API 연동

5. **AI 처리 모듈**
   - `core/ai_processor.py` — Claude API 연동, JSON 파싱

6. **노션 업로드 모듈**
   - `core/notion_uploader.py` — Notion API 연동

7. **UI 구현**
   - `ui/drop_zone.py` — 드래그앤드롭 위젯
   - `ui/main_window.py` — 메인 윈도우 + 진행상황

8. **통합 및 테스트**
   - `main.py` — 전체 연결
   - 단일 이미지 테스트 → 다중 이미지 테스트

---

## 11. requirements.txt 예정 목록

```
PyQt6>=6.6.0
anthropic>=0.25.0
notion-client>=2.2.1
python-dotenv>=1.0.0
pyobjc-framework-Vision>=10.0  # Apple Vision OCR
pyobjc-framework-Cocoa>=10.0
Pillow>=10.0.0
```

---

## 12. README.md 포함 내용 (Claude Code가 작성)

- 프로젝트 소개
- 설치 방법 (`pip install -r requirements.txt`)
- `.env` 설정 방법 (노션 통합 만드는 법 링크 포함)
- 실행 방법 (`python main.py`)
- 노션 DB 초기 설정 (`python setup_notion.py`)

---

## 13. 노션 Integration 설정 가이드

> ⚠️ Claude Code가 `setup_notion.py` 실행 전에 사용자에게 아래 단계를 안내하고 토큰을 요청해야 함

### Step 1 — 노션 Integration 만들기
1. https://www.notion.so/my-integrations 접속
2. **"+ New integration"** 클릭
3. 이름 입력 (예: `SNS Organizer`)
4. 워크스페이스 선택
5. **Submit** 클릭
6. 생성된 **"Internal Integration Secret"** 복사 (`secret_xxx...` 형태)

### Step 2 — .env에 토큰 입력
```
NOTION_API_KEY=secret_여기에붙여넣기
```

### Step 3 — setup_notion.py 실행 (Claude Code가 자동 처리)
```bash
python setup_notion.py
```
- 노션 워크스페이스에 `SNS 글귀 모음` DB 자동 생성
- 생성된 DB ID가 `.env`의 `NOTION_DATABASE_ID`에 자동 기록

### Step 4 — 노션 페이지에 Integration 연결
> ⚠️ 이 단계는 사용자가 직접 해야 함 (API로 자동화 불가)
1. 노션에서 `SNS 글귀 모음` DB가 생성된 페이지로 이동
2. 우측 상단 **"..."** 메뉴 → **"Connections"**
3. 생성한 Integration(`SNS Organizer`) 검색 후 **연결**

---

## 14. Claude Code 단계별 사용자 요청 시나리오

> Claude Code가 구현 중 사용자에게 요청해야 하는 타이밍과 내용

### 🔴 Step 1 시작 전 — Anthropic API 키 요청
```
Claude Code가 사용자에게 요청:
"Anthropic API 키가 필요해요.
https://console.anthropic.com/settings/keys 에서 발급 후 알려주세요.
(sk-ant-... 형태)"
```

### 🔴 Step 3 시작 전 — 노션 Integration 토큰 요청
```
Claude Code가 사용자에게 요청:
"노션 연동을 위해 Integration 토큰이 필요해요.
PRD 13번 가이드의 Step 1~2를 따라 토큰을 만들고 알려주세요.
(secret_... 형태)"
```

### 🔴 setup_notion.py 실행 후 — 페이지 연결 요청
```
Claude Code가 사용자에게 요청:
"노션에 'SNS 글귀 모음' DB가 생성됐어요!
마지막으로 PRD 13번 Step 4에 따라
노션 페이지에 Integration을 연결해주세요. (수동 필요)
완료되면 알려주세요."
```

---

## 15. Claude Code 시작 프롬프트 (복사해서 사용)

```
이 기획서(PRD)를 기반으로 SNS 글귀 노션 자동 정리 앱을 구현해줘.

환경:
- macOS (Apple Silicon M4 Pro)
- Python 3.11+
- PyQt6, Apple Vision API (pyobjc), Claude Haiku 3.5, Notion API

보안 최우선:
- API 키는 .env로만 관리
- .gitignore에 .env 반드시 포함
- 코드 내 하드코딩 절대 금지
- .env.example 파일 제공

구현 순서는 PRD 10번 항목 순서대로 진행해줘.
각 모듈 완성 후 다음으로 넘어가기 전에 확인해줘.

중요: API 키나 노션 토큰이 필요한 시점마다 PRD 14번을 참고해서
나에게 직접 요청해줘. 절대 임의로 진행하지 말고.
```

---

*이 기획서는 Claude Code에서 그대로 사용 가능한 형태로 작성되었습니다.*
