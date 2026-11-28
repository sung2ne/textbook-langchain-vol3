import aiohttp
from langchain_core.tools import tool


@tool
async def fetch_multiple_urls(urls: str) -> str:
    """
    여러 URL의 내용을 동시에 가져옵니다.

    Args:
        urls: 쉼표로 구분된 URL 목록
    """
    url_list = [u.strip() for u in urls.split(",")]

    async def fetch_one(session, url):
        try:
            async with session.get(url, timeout=10) as response:
                text = await response.text()
                return f"{url}: {len(text)} bytes"
        except Exception as e:
            return f"{url}: 오류 - {e}"

    async with aiohttp.ClientSession() as session:
        tasks = [fetch_one(session, url) for url in url_list]
        results = await asyncio.gather(*tasks)

    return "\n".join(results)


# 사용
import asyncio

async def main():
    result = await fetch_multiple_urls.arun(
        "https://example.com, https://google.com"
    )
    print(result)

asyncio.run(main())
