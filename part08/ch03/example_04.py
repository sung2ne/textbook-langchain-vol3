import asyncio
import time
from concurrent.futures import ThreadPoolExecutor
from typing import List, Callable, Any


class ParallelExecutor:
    """병렬 실행기"""

    def __init__(self, max_workers: int = 10):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)

    def execute_parallel(
        self,
        func: Callable,
        items: List[Any],
        **kwargs
    ) -> List[Any]:
        """동기 병렬 실행"""

        futures = [
            self.executor.submit(func, item, **kwargs)
            for item in items
        ]

        results = []
        for future in futures:
            try:
                results.append(future.result())
            except Exception as e:
                results.append(None)

        return results

    async def execute_async_parallel(
        self,
        func: Callable,
        items: List[Any],
        max_concurrency: int = 5
    ) -> List[Any]:
        """비동기 병렬 실행 (동시성 제한)"""

        semaphore = asyncio.Semaphore(max_concurrency)

        async def bounded_call(item):
            async with semaphore:
                return await func(item)

        tasks = [bounded_call(item) for item in items]
        return await asyncio.gather(*tasks, return_exceptions=True)


# 병렬 분석 예시
parallel = ParallelExecutor(max_workers=5)


def analyze_file(file_content: str) -> dict:
    """파일 분석"""
    time.sleep(0.5)  # 시뮬레이션
    return {"lines": len(file_content.split("\n"))}


# files = ["file1 content", "file2 content", "file3 content"]
# results = parallel.execute_parallel(analyze_file, files)
