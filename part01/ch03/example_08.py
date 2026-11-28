from langchain_community.tools import RequestsGetTool
from langchain_community.utilities import TextRequestsWrapper

# 도구 생성 (위험을 알고 쓴다는 표시가 필요함)
requests_tool = RequestsGetTool(
    requests_wrapper=TextRequestsWrapper(),
    allow_dangerous_requests=True
)

# API 호출
result = requests_tool.run("https://api.github.com")
print(result[:500])
