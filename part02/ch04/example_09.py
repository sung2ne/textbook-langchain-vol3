from sqlalchemy import create_engine, text
from langchain_core.tools import tool

# is_safe_query는 앞의 「안전한 SQL 실행」 블록에서 정의한 함수다

# 엔진 생성
engine = create_engine("sqlite:///data.db")


@tool
def sqlalchemy_query(sql: str) -> str:
    """SQLAlchemy로 SQL 쿼리를 실행합니다."""

    # 안전성 검사
    is_safe, message = is_safe_query(sql)
    if not is_safe:
        return f"쿼리 거부: {message}"

    try:
        with engine.connect() as conn:
            result = conn.execute(text(sql))
            rows = result.fetchall()
            columns = result.keys()

            if not rows:
                return "결과가 없습니다."

            output = []
            for row in rows[:20]:
                row_dict = dict(zip(columns, row))
                output.append(str(row_dict))

            return "\n".join(output)

    except Exception as e:
        return f"쿼리 오류: {e}"
