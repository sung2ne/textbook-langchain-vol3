import os
import requests
from langchain_core.tools import tool


@tool
def search_news(query: str) -> str:
    """뉴스를 검색합니다."""
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        return "NEWS_API_KEY 환경 변수가 설정되지 않았습니다."

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "pageSize": 5,
        # NewsAPI 문서에는 한국어 기사만 골라 받는 방법이 없다.
        # language 허용 값에 ko가 없고(ar de en es fr he it nl no pt ru sv ud zh),
        # top-headlines의 country도 us 하나뿐이다.
        # 그래서 language를 빼고 검색어(q)로만 찾는다. 이때는 모든 언어의 기사가 대상이다
    }
    # 키를 apiKey 쿼리 인자로 넣으면 오류 메시지의 URL에 키가 그대로 찍혀
    # 에이전트의 관찰값으로 넘어간다. 문서가 허용하는 X-Api-Key 헤더로 보낸다
    headers = {"X-Api-Key": api_key}

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()

        data = response.json()
        articles = data.get("articles", [])

        if not articles:
            return f"'{query}'에 대한 뉴스가 없습니다."

        results = []
        for i, article in enumerate(articles, 1):
            title = article.get("title", "제목 없음")
            results.append(f"{i}. {title}")

        return "\n".join(results)

    except Exception as e:
        return f"검색 오류: {e}"
