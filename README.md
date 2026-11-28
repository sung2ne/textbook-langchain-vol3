# 깊이 파는 LangChain과 생성형 AI 3권 - 실습 코드

[iBetter Books 교재](https://text.ibetter.kr/langchain-vol3)의 실습 코드 저장소입니다. 본문의 코드 블록을 그대로 모아 만들었습니다(2026-11-28 본문 기준).

에이전트, 도구, LangGraph를 활용한 멀티 에이전트 시스템 구축 과정으로, ReAct 패턴부터 멀티 에이전트 협업, AI 코드 리뷰 에이전트 프로젝트와 프로덕션 운영까지 단계별로 학습합니다.

## 사용 방법

각 브랜치에는 해당 챕터까지의 코드가 누적 적용되어 있습니다. 예제 파일은 `main` 브랜치가 아니라 장별 브랜치에 있으므로, 먼저 원하는 브랜치로 이동합니다.

```bash
# 저장소 클론
git clone https://github.com/sung2ne/textbook-langchain-vol3.git
cd textbook-langchain-vol3

# 원하는 챕터로 이동
git checkout part04/chapter-02   # PART 04의 02장까지 완성된 코드

# 가상환경 생성 및 활성화 (Python 3.12, Windows는 py -V:3.12 -m venv .venv)
python3.12 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 의존성 설치 (PART 00 Ch 03의 requirements.txt와 같은 판으로 고정되어 있습니다)
pip install -r requirements.txt

# 예제 실행 (브랜치 안의 partNN/chNN 폴더에 있습니다)
python part01/ch02/example_01.py
```

`requirements.txt`는 PART 00 Ch 03의 `requirements.txt`를 그대로 옮긴 것입니다(29개 패키지, 모두 `==`로 고정). 이 책은 Python 3.12로 코드를 검증했습니다. 그 밖의 도구는 그 장에서 따로 안내합니다(PART 07 Ch 05의 `pytest-cov`, PART 00 Ch 03의 Jupyter).

## 폴더와 파일 규칙

| 무엇 | 어디에 |
|------|--------|
| 본문이 파일 이름을 붙이지 않은 파이썬 코드 블록 | `partNN/chNN/example_NN.py` (장 안에서 본문 순서대로 번호) |
| 본문이 이름을 붙인 파일 (`check_env.py`, `test_agent.py`, `test_design.py`, `api.py` 등) | 그 장 폴더에 같은 이름으로 |
| PART 07 AI 코드 리뷰 에이전트(`code_review_agent/`)와 PART 08 Ch 04 배포 | 장 폴더마다 그 장까지의 프로젝트 파일 전체 (`part07/ch05/workflow/graph.py`, `part08/ch04/api.py`) |

- 이 책의 예제는 같은 장의 앞 블록에서 만든 객체(`llm`, `tools`, `prompt`, `agent` 등)를 이어서 쓰는 것이 많습니다. 그런 예제는 혼자 실행하면 `NameError`가 납니다. 본문처럼 같은 장의 앞 예제와 한 파일(또는 한 노트북 세션)에서 이어서 실행합니다. PART 01 Ch 04의 예제는 Ch 02의 `llm`·`prompt`·`tools`·`agent`를 이어서 씁니다.
- PART 01 Ch 02는 본문 안내대로 장의 파이썬 블록을 모두 이어 붙여 `example_01.py` 하나로 두었습니다. PART 08 Ch 03의 「시맨틱 캐싱」 블록은 본문 안내대로 앞의 「캐싱 전략」 블록(`example_01.py`) 끝에 이어 붙였습니다.
- 에이전트 예제는 Ollama의 `llama3.2`를 부릅니다. 모델의 답은 실행마다 달라질 수 있습니다.
- PART 07은 장 폴더가 프로젝트 폴더(`code_review_agent/`)입니다. 앞 장의 파일을 이어받고, 본문 트리에 있지만 내용이 없는 `__init__.py`는 빈 파일로 넣었습니다.
  - Ch 01: 「도구 정의」 블록을 본문 안내대로 `tools/parser.py`·`analyzer.py`·`security.py`·`docs.py`로 나눴고, 「초기 파일 생성」 블록을 `# 파일명` 주석마다 나눴습니다. 테스트는 `cd part07/ch01 && python -m pytest test_design.py -v`로 실행합니다.
  - Ch 02: 세 에이전트를 `agents/analyzer.py`·`security.py`·`documenter.py`에 넣었습니다.
  - Ch 03·04: 본문처럼 그 장 안에서 이어서 실행하는 블록이라 `example_NN.py`로 두었습니다. 같은 코드가 Ch 05에서 모듈 파일이 됩니다.
  - Ch 05: 본문 Ch 05의 표대로 Ch 03·04 블록을 `agents/coordinator.py`·`agents/analysis_nodes.py`·`agents/reviewer.py`·`report/templates.py`·`report/generator.py`로 옮겼습니다(표의 import를 맨 위에 더하고 블록 끝 `# 사용 예시` 아래 줄은 뺌). 테스트는 `cd part07/ch05 && python -m pytest tests/ -v`로 실행합니다. `OPENAI_API_KEY`가 없으면 `21 passed, 2 skipped`입니다.
  - `main.py`는 Ch 05부터 실행됩니다. Ch 01~04에서는 본문 Ch 01이 밝힌 대로 아직 `workflow/graph.py`가 없어 실행되지 않습니다.
- PART 07·08에서 `ChatOpenAI`를 쓰는 코드는 `OPENAI_API_KEY`가 있어야 합니다. 모델 ID는 환경 변수 `OPENAI_MODEL`로 바꿀 수 있고 기본값은 `gpt-6-luna`입니다. 키 없이 돌리는 방법(`ChatOllama`로 바꾸기)은 PART 07 Ch 02·03에 있습니다.
- PART 08 Ch 04는 PART 07 Ch 05 프로젝트에 `api.py`·`Dockerfile`·`docker-compose.yml`·`nginx.conf`·`k8s/deployment.yaml`·`.github/workflows/deploy.yml`을 더한 것입니다. API는 `cd part08/ch04 && uvicorn api:app --host 127.0.0.1 --port 8000`으로 띄웁니다. 본문 「컨테이너화」가 문장으로만 안내한 두 파일은 들어 있지 않으니, 이미지를 만들기 전에 저장소 루트의 `requirements.txt`를 `part08/ch04/`에 복사하고 `part08/ch04/.dockerignore`에 `.env` 한 줄을 적습니다. 워크플로 파일은 장 폴더 아래에 있어 이 저장소에서는 GitHub Actions가 돌지 않습니다.
- 본문이 코드 블록 없이 문장으로만 안내한 수정은 들어 있지 않습니다. `.env`는 저장소에 넣지 않으므로 `.env.example`을 복사해 씁니다.

## 브랜치 목록

총 **39개** 브랜치가 PART 00부터 PART 09까지 챕터별로 제공됩니다.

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

- **언어**: Python 3.11~3.14 (3.12로 검증)
- **LLM 프레임워크**: LangChain 1.5.2 (`langchain-core` 1.8.5, 옛 에이전트 API는 `langchain-classic` 1.1.0)
- **에이전트 프레임워크**: LangGraph 1.2.24 (`langgraph-checkpoint-sqlite` 3.1.3)
- **로컬 LLM**: Ollama (`llama3.2`, 임베딩 `nomic-embed-text`)
- **클라우드 LLM(선택)**: OpenAI (`langchain-openai` 1.8.5, PART 07·08)
- **도구**: DuckDuckGo 검색(`ddgs` 9.16.1), Wikipedia, `numexpr`, SQLAlchemy 2.1.9
- **벡터 데이터베이스**: Chroma (`langchain-chroma` 1.2.0, `chromadb` 1.5.9)
- **API 서버**: FastAPI 0.165.0 + Uvicorn 0.54.0

## 실행 준비

```bash
# Ollama 설치 후 모델 다운로드 (PART 00 Ch 03)
ollama pull llama3.2
ollama pull nomic-embed-text

# 환경 변수 (필요한 경우)
cp .env.example .env
```

## 라이선스

이 저장소는 [깊이 파는 LangChain과 생성형 AI 3권](https://text.ibetter.kr/langchain-vol3) 교재의 실습 코드입니다.
