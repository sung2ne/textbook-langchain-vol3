import os
import requests
from langchain.tools import tool


@tool
def search_news(query: str) -> str:
    """뉴스를 검색합니다."""
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        return "NEWS_API_KEY 환경 변수가 설정되지 않았습니다."

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "apiKey": api_key,
        "pageSize": 5,
        "language": "ko"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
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
