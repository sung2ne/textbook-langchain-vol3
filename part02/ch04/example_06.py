from langchain_ollama import OllamaLLM
from langchain.prompts import PromptTemplate


def text_to_sql(question: str, schema: str, llm) -> str:
    """자연어 질문을 SQL로 변환"""

    prompt_template = """다음 데이터베이스 스키마를 기반으로 SQL 쿼리를 작성하세요.

스키마:
{schema}

질문: {question}

규칙:
- SELECT 쿼리만 작성
- 결과는 최대 20개로 제한 (LIMIT 20)
- SQL 쿼리만 출력 (설명 없이)

SQL:"""

    prompt = PromptTemplate.from_template(prompt_template)
    formatted = prompt.format(schema=schema, question=question)

    response = llm.invoke(formatted)
    return response.strip()


# 사용
llm = OllamaLLM(model="llama4")

schema = """
users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, created_at TEXT)
orders (id INTEGER PRIMARY KEY, user_id INTEGER, amount REAL, status TEXT)
products (id INTEGER PRIMARY KEY, name TEXT, price REAL, stock INTEGER)
"""

question = "가장 비싼 상품 5개를 보여줘"
sql = text_to_sql(question, schema, llm)
print(f"생성된 SQL: {sql}")
