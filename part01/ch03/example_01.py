from langchain_community.tools import DuckDuckGoSearchRun

# 도구 생성
search = DuckDuckGoSearchRun()

# 직접 사용
result = search.run("파이썬 최신 버전")
print(result)
