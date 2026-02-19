import time
from contextlib import contextmanager


@contextmanager
def timer(name: str):
    """실행 시간 측정"""
    start = time.time()
    yield
    elapsed = time.time() - start
    print(f"⏱️ {name}: {elapsed:.2f}초")


# 사용
with timer("에이전트 실행"):
    result = executor.invoke({"input": "복잡한 질문"})
