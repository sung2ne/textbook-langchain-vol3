import os

# LangSmith 설정
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "your_api_key"
os.environ["LANGCHAIN_PROJECT"] = "agent-debugging"

# 이제 모든 실행이 LangSmith에 기록됨
result = executor.invoke({"input": "테스트 질문"})

# LangSmith 웹에서 상세 트레이스 확인 가능
# https://smith.langchain.com
