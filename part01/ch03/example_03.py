from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper

# 도구 생성
wikipedia = WikipediaQueryRun(
    api_wrapper=WikipediaAPIWrapper(
        lang="ko",  # 한국어 위키백과
        top_k_results=1,
        doc_content_chars_max=1000
    )
)

# 직접 사용
result = wikipedia.run("인공지능")
print(result)
