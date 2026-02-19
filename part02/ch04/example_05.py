import sqlite3
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type, Optional


class DatabaseConfig:
    """데이터베이스 설정"""
    def __init__(self, db_path: str, read_only: bool = True):
        self.db_path = db_path
        self.read_only = read_only


class SQLQueryInput(BaseModel):
    table: str = Field(description="테이블 이름")
    columns: str = Field(default="*", description="조회할 컬럼 (쉼표 구분)")
    where: str = Field(default="", description="WHERE 조건 (선택)")
    limit: int = Field(default=20, description="최대 결과 수")


class DatabaseQueryTool(BaseTool):
    """데이터베이스 쿼리 도구"""

    name: str = "db_query"
    description: str = "데이터베이스 테이블을 조회합니다."
    args_schema: Type[BaseModel] = SQLQueryInput

    config: DatabaseConfig = None

    def __init__(self, db_path: str, read_only: bool = True):
        super().__init__()
        self.config = DatabaseConfig(db_path, read_only)

    def _validate_table_name(self, table: str) -> bool:
        """테이블 이름 검증"""
        return bool(re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', table))

    def _run(self, table: str, columns: str = "*", where: str = "", limit: int = 20) -> str:
        if not self._validate_table_name(table):
            return "유효하지 않은 테이블 이름입니다."

        try:
            conn = sqlite3.connect(self.config.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # 쿼리 구성
            sql = f"SELECT {columns} FROM {table}"
            params = []

            if where:
                sql += f" WHERE {where}"

            sql += f" LIMIT ?"
            params.append(limit)

            cursor.execute(sql, params)
            rows = cursor.fetchall()
            conn.close()

            if not rows:
                return "결과가 없습니다."

            result = [f"{len(rows)}개 결과:"]
            for row in rows:
                result.append(str(dict(row)))

            return "\n".join(result)

        except sqlite3.Error as e:
            return f"쿼리 오류: {e}"

    async def _arun(self, **kwargs) -> str:
        return self._run(**kwargs)


# 사용
db_tool = DatabaseQueryTool(db_path="data.db")
result = db_tool.run({
    "table": "users",
    "columns": "id, name, email",
    "where": "id > 5",
    "limit": 10
})
print(result)
