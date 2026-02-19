@tool
def get_schema() -> str:
    """데이터베이스 테이블 구조를 반환합니다."""
    db_path = "data.db"

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 모든 테이블 조회
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        if not tables:
            return "테이블이 없습니다."

        result = ["데이터베이스 스키마:"]
        result.append("=" * 40)

        for (table_name,) in tables:
            result.append(f"\n📋 {table_name}")
            result.append("-" * 20)

            # 테이블 구조
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()

            for col in columns:
                cid, name, col_type, notnull, default, pk = col
                flags = []
                if pk:
                    flags.append("PK")
                if notnull:
                    flags.append("NOT NULL")
                flag_str = f" ({', '.join(flags)})" if flags else ""
                result.append(f"  - {name}: {col_type}{flag_str}")

            # 행 수
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            result.append(f"  총 {count}개 행")

        conn.close()
        return "\n".join(result)

    except sqlite3.Error as e:
        return f"스키마 조회 오류: {e}"
