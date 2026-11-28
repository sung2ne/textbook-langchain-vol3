# 보안을 위해 제한된 환경에서만 사용
# 프로덕션에서는 샌드박스 필요

from langchain_core.tools import tool
from langchain_experimental.tools import PythonREPLTool

python_repl = PythonREPLTool()

# 위험한 코드 실행 방지
dangerous_patterns = ["import os", "import sys", "eval(", "exec("]

@tool
def safe_python(code: str) -> str:
    """안전한 Python 코드만 실행합니다."""
    for pattern in dangerous_patterns:
        if pattern in code:
            return f"보안: '{pattern}' 사용 불가"

    return python_repl.run(code)
