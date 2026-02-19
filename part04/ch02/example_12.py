import asyncio
from langgraph.graph import StateGraph, END
from typing import TypedDict


class AsyncState(TypedDict):
    data: str


async def async_fetch(state: AsyncState) -> AsyncState:
    """비동기 데이터 가져오기"""
    await asyncio.sleep(1)  # 네트워크 요청 시뮬레이션
    return {"data": f"fetched: {state['data']}"}


async def async_process(state: AsyncState) -> AsyncState:
    """비동기 처리"""
    await asyncio.sleep(0.5)
    return {"data": f"processed: {state['data']}"}


graph = StateGraph(AsyncState)

graph.add_node("fetch", async_fetch)
graph.add_node("process", async_process)

graph.set_entry_point("fetch")
graph.add_edge("fetch", "process")
graph.add_edge("process", END)

app = graph.compile()


# 비동기 실행
async def main():
    result = await app.ainvoke({"data": "initial"})
    print(result)


asyncio.run(main())
