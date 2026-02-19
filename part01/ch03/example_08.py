from langchain_community.tools import RequestsGetTool
from langchain_community.utilities import TextRequestsWrapper

# 도구 생성
requests_tool = RequestsGetTool(
    requests_wrapper=TextRequestsWrapper()
)

# API 호출
result = requests_tool.run("https://api.github.com")
print(result[:500])
