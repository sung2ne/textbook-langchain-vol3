import asyncio
import time
from concurrent.futures import Future
from typing import List, Callable, Any, Optional
from dataclasses import dataclass
from queue import Queue, Empty
import threading


@dataclass
class BatchRequest:
    """배치 요청"""
    id: str
    data: Any
    future: Future  # 스레드 사이에서 써도 되는 concurrent.futures.Future


class BatchProcessor:
    """배치 처리기"""

    def __init__(
        self,
        process_func: Callable,
        batch_size: int = 10,
        max_wait_time: float = 0.1
    ):
        self.process_func = process_func
        self.batch_size = batch_size
        self.max_wait_time = max_wait_time
        self.queue: Queue = Queue()
        self.running = False
        self._worker_thread: Optional[threading.Thread] = None

    def start(self):
        """배치 처리 시작"""
        self.running = True
        self._worker_thread = threading.Thread(target=self._worker)
        self._worker_thread.daemon = True
        self._worker_thread.start()

    def stop(self):
        """배치 처리 중지"""
        self.running = False
        if self._worker_thread:
            self._worker_thread.join()

    def _worker(self):
        """배치 처리 워커"""
        while self.running:
            batch: List[BatchRequest] = []
            start_time = time.time()

            # 배치 수집
            while len(batch) < self.batch_size:
                elapsed = time.time() - start_time

                if elapsed >= self.max_wait_time and batch:
                    break

                try:
                    remaining_wait = max(0, self.max_wait_time - elapsed)
                    request = self.queue.get(timeout=remaining_wait)
                    batch.append(request)
                except Empty:
                    break

            if batch:
                self._process_batch(batch)

    def _process_batch(self, batch: List[BatchRequest]):
        """배치 처리"""
        try:
            # 배치로 처리
            inputs = [req.data for req in batch]
            results = self.process_func(inputs)

            # 결과 분배
            for req, result in zip(batch, results):
                req.future.set_result(result)

        except Exception as e:
            for req in batch:
                req.future.set_exception(e)

    async def submit(self, data: Any) -> Any:
        """요청 제출"""
        future: Future = Future()

        request = BatchRequest(
            id=str(time.time()),
            data=data,
            future=future
        )

        self.queue.put(request)

        # 워커 스레드가 결과를 넣으면 이벤트 루프가 깨어나 이어서 실행한다
        return await asyncio.wrap_future(future)


# 배치 LLM 호출
def batch_llm_call(prompts: List[str]) -> List[str]:
    """배치 LLM 호출"""
    # 실제로는 llm.batch(prompts)로 여러 입력을 한 번에 처리한다
    return [f"응답: {p[:20]}" for p in prompts]


# 사용 예시
# batch_processor = BatchProcessor(batch_llm_call, batch_size=5, max_wait_time=0.5)
# batch_processor.start()
#
# async def main():
#     tasks = [batch_processor.submit(f"프롬프트 {i}") for i in range(20)]
#     results = await asyncio.gather(*tasks)
#     print(results)
#
# asyncio.run(main())
