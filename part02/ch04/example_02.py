import sqlite3
from langchain_core.tools import tool


@tool
def query_database(sql: str) -> str:
    """
    SQLite 데이터베이스에 SQL 쿼리를 실행합니다.

    Args:
        sql: 실행할 SQL 쿼리
    """
    db_path = "data.db"

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(sql)

        # SELECT 쿼리
        if sql.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]

            if not rows:
                return "결과가 없습니다."

            # 결과 포맷팅
            result = [f"컬럼: {', '.join(columns)}"]
            result.append("-" * 40)

            for row in rows[:20]:  # 최대 20개
                result.append(str(row))

            if len(rows) > 20:
                result.append(f"... 외 {len(rows) - 20}개 행")

            conn.close()
            return "\n".join(result)

        # INSERT, UPDATE, DELETE
        else:
            conn.commit()
            affected = cursor.rowcount
            conn.close()
            return f"실행 완료. {affected}개 행 영향받음."

    except sqlite3.Error as e:
        return f"SQL 오류: {e}"
    except Exception as e:
        return f"오류: {e}"
