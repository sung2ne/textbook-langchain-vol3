import os
import requests
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type


class GitHubSearchInput(BaseModel):
    query: str = Field(description="검색 키워드")
    language: str = Field(default="", description="프로그래밍 언어")


class GitHubSearchTool(BaseTool):
    """GitHub 저장소 검색 도구"""

    name: str = "github_search"
    description: str = "GitHub 저장소를 검색합니다."
    args_schema: Type[BaseModel] = GitHubSearchInput

    # API 설정
    base_url: str = "https://api.github.com"
    token: str = ""

    def __init__(self, token: str = ""):
        super().__init__()
        self.token = token

    def _get_headers(self):
        headers = {"Accept": "application/vnd.github+json"}  # GitHub REST 문서의 권장 값
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        return headers

    def _run(self, query: str, language: str = "") -> str:
        search_query = query
        if language:
            search_query += f" language:{language}"

        url = f"{self.base_url}/search/repositories"
        params = {"q": search_query, "per_page": 5}

        try:
            response = requests.get(
                url,
                params=params,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()

            data = response.json()
            items = data.get("items", [])

            if not items:
                return "검색 결과가 없습니다."

            results = []
            for repo in items:
                name = repo["full_name"]
                stars = repo["stargazers_count"]
                # 설명이 없는 저장소는 description이 null(None)로 온다
                desc = (repo.get("description") or "설명 없음")[:50]
                results.append(f"⭐ {stars} - {name}\n   {desc}")

            return "\n".join(results)

        except Exception as e:
            return f"검색 오류: {e}"

    async def _arun(self, query: str, language: str = "") -> str:
        return self._run(query, language)


# 사용
github_tool = GitHubSearchTool(token=os.getenv("GITHUB_TOKEN", ""))
result = github_tool.run({"query": "langchain", "language": "python"})
print(result)
