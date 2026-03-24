# SNS 글귀 노션 정리기

SNS에서 캡처한 자기개발 글귀 이미지를 드래그앤드롭하면
**OCR → AI 요약/태그 → 노션 DB 자동 저장**까지 원클릭으로 처리하는 macOS 앱

---

## 요구사항

- macOS (Apple Silicon / Intel)
- Python 3.11+

---

## 설치

```bash
pip install -r requirements.txt
```

---

## .env 설정

`.env.example`을 복사해서 `.env`로 이름 변경 후 값 입력:

```bash
cp .env.example .env
```

```
ANTHROPIC_API_KEY=sk-ant-...       # https://console.anthropic.com/settings/keys
NOTION_API_KEY=secret_...          # 아래 노션 설정 참고
NOTION_DATABASE_ID=                # setup_notion.py 실행 후 자동 입력됨
```

---

## 노션 Integration 설정

1. https://www.notion.so/my-integrations 접속
2. **+ New integration** 클릭 → 이름 입력 → Submit
3. 생성된 **Internal Integration Secret** 복사 → `.env`의 `NOTION_API_KEY`에 입력

---

## 노션 DB 초기 생성

```bash
python setup_notion.py
```

- 워크스페이스에 `SNS 글귀 모음` DB 자동 생성
- `.env`의 `NOTION_DATABASE_ID` 자동 기록
- 생성 후 노션에서 해당 DB 페이지 → `...` → Connections → Integration 연결 (수동)

---

## 실행

```bash
python main.py
```

---

## 사용 방법

1. 앱 실행 후 이미지를 드롭존에 드래그앤드롭 (여러 장 동시 가능)
2. 자동으로 OCR → AI 분석 → 노션 저장 진행
3. ✅ 완료 후 파란 링크 클릭 → 노션 페이지 바로 열기

---

## 비용

| 항목 | 비용 |
|------|------|
| Apple Vision OCR | 무료 (macOS 내장) |
| Claude Haiku (이미지 1장) | 약 $0.001~0.002 |
| Notion API | 무료 |
