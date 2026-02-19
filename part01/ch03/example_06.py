from langchain_experimental.tools import PythonREPLTool

# 도구 생성
python_repl = PythonREPLTool()

# 직접 사용
code = """
import math
radius = 5
area = math.pi * radius ** 2
print(f"원의 넓이: {area:.2f}")
"""
result = python_repl.run(code)
print(result)
