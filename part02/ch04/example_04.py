from langchain_core.tools import tool
import sqlite3


@tool
def search_users(name: str) -> str:
    """
    이름으로 사용자를 검색합니다.

    Args:
        name: 검색할 이름 (부분 일치)
    """
    db_path = "data.db"

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 파라미터 바인딩으로 SQL 인젝션 방지
        cursor.execute(
            "SELECT * FROM users WHERE name LIKE ?",
            (f"%{name}%",)
        )

        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        conn.close()

        if not rows:
            return f"'{name}'과 일치하는 사용자가 없습니다."

        result = [f"{len(rows)}명 발견:"]
        for row in rows:
            user_dict = dict(zip(columns, row))
            result.append(f"  - {user_dict}")

        return "\n".join(result)

    except sqlite3.Error as e:
        return f"검색 오류: {e}"


@tool
def get_user_by_id(user_id: int) -> str:
    """
    ID로 사용자를 조회합니다.

    Args:
        user_id: 사용자 ID
    """
    db_path = "data.db"

    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return f"ID {user_id} 사용자를 찾을 수 없습니다."

        return str(dict(row))

    except sqlite3.Error as e:
        return f"조회 오류: {e}"
