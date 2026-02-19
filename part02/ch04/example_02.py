from langchain.tools import tool
import sqlite3
import re


# 허용된 쿼리 유형
ALLOWED_OPERATIONS = ["SELECT"]


def is_safe_query(sql: str) -> tuple:
    """쿼리 안전성 검사"""
    sql_upper = sql.strip().upper()

    # 기본 검사
    operation = sql_upper.split()[0] if sql_upper else ""

    if operation not in ALLOWED_OPERATIONS:
        return False, f"'{operation}'는 허용되지 않습니다. SELECT만 가능합니다."

    # 위험한 키워드 검사
    dangerous = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "TRUNCATE"]
    for keyword in dangerous:
        if keyword in sql_upper:
            return False, f"'{keyword}'는 사용할 수 없습니다."

    # 세미콜론으로 여러 쿼리 방지
    if sql.count(";") > 1:
        return False, "여러 쿼리를 동시에 실행할 수 없습니다."

    return True, ""


@tool
def safe_query(sql: str) -> str:
    """
    안전한 SELECT 쿼리만 실행합니다.

    Args:
        sql: SELECT 쿼리
    """
    # 안전성 검사
    is_safe, message = is_safe_query(sql)
    if not is_safe:
        return f"쿼리 거부: {message}"

    db_path = "data.db"

    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # 딕셔너리 형태로
        cursor = conn.cursor()
        cursor.execute(sql)

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "결과가 없습니다."

        # 결과 포맷팅
        result = []
        for row in rows[:20]:
            result.append(dict(row))

        return str(result)

    except sqlite3.Error as e:
        return f"SQL 오류: {e}"
