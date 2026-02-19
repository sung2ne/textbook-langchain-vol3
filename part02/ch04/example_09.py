import sqlite3
from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import tool
from langchain.prompts import PromptTemplate


# 샘플 데이터베이스 생성
def create_sample_db():
    conn = sqlite3.connect("sample.db")
    cursor = conn.cursor()

    # 테이블 생성
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT,
            price REAL,
            category TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            product_id INTEGER,
            quantity INTEGER,
            order_date TEXT
        )
    """)

    # 샘플 데이터
    products = [
        (1, "노트북", 1500000, "전자기기"),
        (2, "마우스", 30000, "전자기기"),
        (3, "키보드", 80000, "전자기기"),
        (4, "모니터", 400000, "전자기기"),
        (5, "책상", 200000, "가구"),
    ]

    orders = [
        (1, 1, 2, "2024-01-15"),
        (2, 2, 5, "2024-01-16"),
        (3, 3, 3, "2024-01-17"),
        (4, 1, 1, "2024-01-18"),
    ]

    cursor.executemany("INSERT OR REPLACE INTO products VALUES (?,?,?,?)", products)
    cursor.executemany("INSERT OR REPLACE INTO orders VALUES (?,?,?,?)", orders)

    conn.commit()
    conn.close()


create_sample_db()


# 도구 정의
@tool
def list_tables() -> str:
    """데이터베이스의 테이블 목록을 반환합니다."""
    conn = sqlite3.connect("sample.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    return f"테이블: {', '.join(tables)}"


@tool
def describe_table(table_name: str) -> str:
    """테이블 구조를 반환합니다."""
    conn = sqlite3.connect("sample.db")
    cursor = conn.cursor()
    try:
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        result = [f"{table_name} 구조:"]
        for col in columns:
            result.append(f"  - {col[1]} ({col[2]})")
        conn.close()
        return "\n".join(result)
    except:
        conn.close()
        return "테이블을 찾을 수 없습니다."


@tool
def run_query(sql: str) -> str:
    """SELECT 쿼리를 실행합니다."""
    if not sql.strip().upper().startswith("SELECT"):
        return "SELECT 쿼리만 실행할 수 있습니다."

    conn = sqlite3.connect("sample.db")
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        conn.close()

        if not rows:
            return "결과가 없습니다."

        result = []
        for row in rows:
            result.append(str(dict(zip(columns, row))))
        return "\n".join(result)
    except Exception as e:
        conn.close()
        return f"쿼리 오류: {e}"


# 에이전트 설정
tools = [list_tables, describe_table, run_query]

PROMPT = """You are a database assistant. Use the available tools to answer questions about the database. Respond in Korean.

Tools:
{tools}

Format:
Question: the question
Thought: your thinking
Action: tool name from [{tool_names}]
Action Input: input for the tool
Observation: tool result
... (repeat as needed)
Thought: I have the answer
Final Answer: your answer in Korean

Question: {input}
Thought: {agent_scratchpad}"""

prompt = PromptTemplate.from_template(PROMPT)

llm = OllamaLLM(model="llama4")
agent = create_react_agent(llm, tools, prompt)
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True
)

# 테스트
questions = [
    "어떤 테이블들이 있어?",
    "products 테이블 구조를 알려줘",
    "가격이 10만원 이상인 상품을 보여줘"
]

for q in questions:
    print(f"\n질문: {q}")
    result = executor.invoke({"input": q})
    print(f"답변: {result['output']}")
    print("=" * 50)
