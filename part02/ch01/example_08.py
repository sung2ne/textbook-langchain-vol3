import aiohttp
from langchain_core.tools import tool


@tool
async def fetch_url(url: str) -> str:
    """URL의 내용을 가져옵니다."""
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            text = await response.text()
            return text[:500]  # 처음 500자만


# 비동기 실행
import asyncio

async def main():
    result = await fetch_url.arun("https://example.com")
    print(result)

asyncio.run(main())
