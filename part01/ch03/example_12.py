from langchain_community.tools import (
    DuckDuckGoSearchRun,
    DuckDuckGoSearchResults,
    WikipediaQueryRun,
    ArxivQueryRun,
    PubmedQueryRun,
)

# 각 도구의 특성
print(DuckDuckGoSearchRun().description)
print(WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper()).description)
