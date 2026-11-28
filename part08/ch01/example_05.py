import signal
from contextlib import contextmanager
import asyncio
from typing import Any, Callable
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout


class TimeoutManager:
    """타임아웃 관리자"""

    def __init__(self, default_timeout: int = 30):
        self.default_timeout = default_timeout
        self.executor = ThreadPoolExecutor(max_workers=10)

    @contextmanager
    def timeout(self, seconds: int = None):
        """타임아웃 컨텍스트 매니저 (Unix, 메인 스레드 전용)"""
        seconds = seconds or self.default_timeout

        def handler(signum, frame):
            raise TimeoutError(f"{seconds}초 타임아웃")

        # 시그널 설정
        old_handler = signal.signal(signal.SIGALRM, handler)
        signal.alarm(seconds)

        try:
            yield
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)

    def run_with_timeout(
        self,
        func: Callable,
        timeout: int = None,
        *args,
        **kwargs
    ) -> Any:
        """타임아웃 포함 실행 (크로스 플랫폼)"""

        timeout = timeout or self.default_timeout

        future = self.executor.submit(func, *args, **kwargs)

        try:
            return future.result(timeout=timeout)
        except FuturesTimeout:
            future.cancel()
            raise TimeoutError(f"{timeout}초 타임아웃")

    async def run_async_with_timeout(
        self,
        coro,
        timeout: int = None
    ) -> Any:
        """비동기 타임아웃 실행"""

        timeout = timeout or self.default_timeout

        try:
            return await asyncio.wait_for(coro, timeout=timeout)
        except asyncio.TimeoutError:
            raise TimeoutError(f"{timeout}초 타임아웃")


# 사용 예시
timeout_mgr = TimeoutManager(default_timeout=30)


def slow_operation():
    time.sleep(5)
    return "완료"


# 타임아웃 실행
# result = timeout_mgr.run_with_timeout(slow_operation, timeout=3)
