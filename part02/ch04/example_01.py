# 연습용 data.db 만들기 (다시 실행해도 내용이 같다)
import sqlite3

names = ["김철수", "이영희", "박민수", "최지은", "정다은", "김민준", "한서연", "오지훈"]

conn = sqlite3.connect("data.db")
conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        created_at TEXT
    )
""")
conn.executemany(
    "INSERT OR REPLACE INTO users VALUES (?, ?, ?, ?)",
    [(i, name, f"user{i}@example.com", f"2024-{i:02d}-15") for i, name in enumerate(names, 1)],
)
conn.commit()
conn.close()
