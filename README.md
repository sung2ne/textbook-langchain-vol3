# 소설처럼 읽는 LangChain과 생성형 AI 3권 - 실습 코드

[iBetter Books 교재](https://text.ibetter.kr/langchain-vol3)의 실습 코드 저장소입니다.

에이전트, 도구, LangGraph를 활용한 멀티 에이전트 시스템 구축 과정으로, ReAct 패턴부터 복잡한 멀티 에이전트 협업까지 단계별로 학습합니다.

## 사용 방법

원하는 챕터의 브랜치를 체크아웃하면 해당 시점까지의 완성된 프로젝트를 받을 수 있습니다.

```bash
# 저장소 클론
git clone https://github.com/sung2ne/textbook-langchain-vol3.git
cd textbook-langchain-vol3

# 가상환경 생성 및 활성화
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 원하는 챕터로 이동
git checkout part04/chapter-02   # PART 04의 02장까지 완성된 코드
```

## 브랜치 목록

각 브랜치는 해당 챕터까지의 코드가 누적 적용되어 독립적으로 실행 가능합니다. 총 **39개** 브랜치가 제공됩니다.

### PART 00. 3권 시작

| 브랜치 | 내용 |
|--------|------|
| `part00/chapter-01` | 2권 복습 |
| `part00/chapter-02` | 에이전트 소개 |
| `part00/chapter-03` | 3권 환경 설정 |

### PART 01. 에이전트 기초

| 브랜치 | 내용 |
|--------|------|
| `part01/chapter-01` | ReAct 패턴 이해 |
| `part01/chapter-02` | 기본 에이전트 만들기 |
| `part01/chapter-03` | 내장 도구 활용 |
| `part01/chapter-04` | 에이전트 실행과 디버깅 |

### PART 02. 도구 만들기

| 브랜치 | 내용 |
|--------|------|
| `part02/chapter-01` | 커스텀 도구 개발 |
| `part02/chapter-02` | API 연동 도구 |
| `part02/chapter-03` | 파일 처리 도구 |
| `part02/chapter-04` | 데이터베이스 도구 |

### PART 03. 고급 에이전트

| 브랜치 | 내용 |
|--------|------|
| `part03/chapter-01` | 계획형 에이전트 |
| `part03/chapter-02` | 자기 수정 에이전트 |
| `part03/chapter-03` | 메모리 활용 |
| `part03/chapter-04` | 구조화된 출력 |

### PART 04. LangGraph 기초

| 브랜치 | 내용 |
|--------|------|
| `part04/chapter-01` | LangGraph 소개 |
| `part04/chapter-02` | 상태와 노드 |
| `part04/chapter-03` | 조건부 분기 |
| `part04/chapter-04` | 기본 에이전트 그래프 |

### PART 05. LangGraph 심화

| 브랜치 | 내용 |
|--------|------|
| `part05/chapter-01` | 체크포인트와 상태 저장 |
| `part05/chapter-02` | 서브그래프 |
| `part05/chapter-03` | 인터럽트와 휴먼인더루프 |
| `part05/chapter-04` | 고급 패턴 |

### PART 06. 멀티 에이전트

| 브랜치 | 내용 |
|--------|------|
| `part06/chapter-01` | 슈퍼바이저 패턴 |
| `part06/chapter-02` | 계층적 에이전트 |
| `part06/chapter-03` | 협업 에이전트 |
| `part06/chapter-04` | 에이전트 통신 |

### PART 07. 세 번째 프로젝트

| 브랜치 | 내용 |
|--------|------|
| `part07/chapter-01` | 프로젝트 설계 |
| `part07/chapter-02` | 분석 에이전트 구현 |
| `part07/chapter-03` | 리뷰 워크플로우 |
| `part07/chapter-04` | 보고서 생성 |
| `part07/chapter-05` | 통합 및 테스트 |

### PART 08. 프로덕션 운영

| 브랜치 | 내용 |
|--------|------|
| `part08/chapter-01` | 에러 처리와 복구 |
| `part08/chapter-02` | 모니터링과 로깅 |
| `part08/chapter-03` | 성능 최적화 |
| `part08/chapter-04` | 배포 전략 |

### PART 09. 마무리

| 브랜치 | 내용 |
|--------|------|
| `part09/chapter-01` | 전체 복습 |
| `part09/chapter-02` | 프로젝트 아이디어 |
| `part09/chapter-03` | 다음 단계 |

## 기술 스택

- **언어**: Python 3.11+
- **LLM 프레임워크**: LangChain 0.3.x
- **에이전트 프레임워크**: LangGraph 0.2.x
- **벡터 데이터베이스**: ChromaDB, FAISS
- **로컬 LLM**: Ollama
- **클라우드 LLM**: OpenAI GPT-4o-mini
- **웹 UI**: Streamlit
- **API 서버**: FastAPI + Uvicorn

## 실행 방법

```bash
# 의존성 설치
pip install -r requirements.txt

# OpenAI API 키 설정
cp .env.example .env
# .env 파일에 OPENAI_API_KEY 입력

# Ollama 설치 및 모델 다운로드 (로컬 LLM 사용 시)
ollama pull llama4

# 예제 실행
python example_01.py

# FastAPI 서버 실행 (필요한 경우)
uvicorn main:app --reload
```

## 라이선스

이 저장소는 [소설처럼 읽는 LangChain과 생성형 AI 3권](https://text.ibetter.kr/langchain-vol3) 교재의 실습 코드입니다.
