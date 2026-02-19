import asyncio
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class State(TypedDict):
    items: Annotated[List[str], add]


async def async_process(state: State) -> dict:
    await asyncio.sleep(0.1)
    return {"items": ["processed"]}


graph = StateGraph(State)
graph.add_node("process", async_process)
graph.set_entry_point("process")
graph.add_edge("process", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)


async def main():
    config = {"configurable": {"thread_id": "async-thread"}}

    result = await app.ainvoke({"items": ["start"]}, config)
    print(result)

    # 비동기 상태 조회
    state = await app.aget_state(config)
    print(f"상태: {state.values}")


asyncio.run(main())
