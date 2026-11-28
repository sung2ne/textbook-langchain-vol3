import os
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type


class SafeFileInput(BaseModel):
    file_path: str = Field(description="파일 경로")


class SafeFileReadTool(BaseTool):
    """보안이 강화된 파일 읽기 도구"""

    name: str = "safe_read"
    description: str = "허용된 디렉토리 내 파일만 읽습니다."
    args_schema: Type[BaseModel] = SafeFileInput

    # 허용된 디렉토리
    allowed_dirs: list = ["/tmp", "./data", "./output"]

    def _is_path_allowed(self, path: str) -> bool:
        """경로가 허용된 디렉토리 내에 있는지 확인"""
        # realpath는 ..과 심볼릭 링크를 풀어 실제 위치를 돌려준다
        real_path = os.path.realpath(path)
        for allowed in self.allowed_dirs:
            allowed_real = os.path.realpath(allowed)
            # 문자열 접두어(startswith)로 비교하면 ./data_secret도 ./data 안으로 통과하므로
            # 경로 단위로 비교한다
            if os.path.commonpath([real_path, allowed_real]) == allowed_real:
                return True
        return False

    def _run(self, file_path: str) -> str:
        if not self._is_path_allowed(file_path):
            return f"접근 거부: {file_path}는 허용된 디렉토리가 아닙니다."

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()[:5000]
        except Exception as e:
            return f"파일 읽기 오류: {e}"

    async def _arun(self, file_path: str) -> str:
        return self._run(file_path)


# 사용
safe_read = SafeFileReadTool(allowed_dirs=["./data"])
result = safe_read.run({"file_path": "./data/sample.txt"})
