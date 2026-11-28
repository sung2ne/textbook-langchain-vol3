# 앞의 「안전한 SQL 실행」(is_safe_query)과 「텍스트-to-SQL」(text_to_sql) 블록에 이어서 실행한다
@tool
def ask_database(question: str) -> str:
    """
    자연어로 데이터베이스를 조회합니다.

    Args:
        question: 자연어 질문 (예: "주문이 가장 많은 사용자는?")
    """
    db_path = "data.db"

    try:
        # 스키마 조회
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        schema_parts = []
        for (table_name,) in tables:
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            col_defs = [f"{col[1]} {col[2]}" for col in columns]
            schema_parts.append(f"{table_name} ({', '.join(col_defs)})")

        schema = "\n".join(schema_parts)

        # SQL 생성
        llm = OllamaLLM(model="llama3.2")
        sql = text_to_sql(question, schema, llm)

        # 안전성 검사
        is_safe, message = is_safe_query(sql)
        if not is_safe:
            return f"생성된 쿼리가 안전하지 않습니다: {message}"

        # 실행
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        conn.close()

        if not rows:
            return "결과가 없습니다."

        result = [f"쿼리: {sql}", "-" * 40]
        for row in rows[:20]:
            row_dict = dict(zip(columns, row))
            result.append(str(row_dict))

        return "\n".join(result)

    except Exception as e:
        return f"오류: {e}"
