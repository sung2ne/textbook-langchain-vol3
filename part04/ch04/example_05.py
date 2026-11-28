from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add
import asyncio


class ParallelToolState(TypedDict):
    input: str
    tools_to_call: List[dict]
    tool_results: Annotated[List[str], add]
    final_answer: str


async def parallel_tool_execution(state: ParallelToolState) -> ParallelToolState:
    """병렬 도구 실행"""
    tools_to_call = state["tools_to_call"]

    async def run_tool(tool_call):
        tool_name = tool_call["name"]
        tool_input = tool_call["input"]

        if tool_name in tool_map:
            # ainvoke 를 await 해야 도구들이 동시에 실행된다(run 은 차례로 실행됨)
            result = await tool_map[tool_name].ainvoke(tool_input)
            return f"{tool_name}: {result}"
        return f"{tool_name}: 도구를 찾을 수 없음"

    # 병렬 실행
    results = await asyncio.gather(*[
        run_tool(tc) for tc in tools_to_call
    ])

    return {"tool_results": list(results)}


def plan_tools(state: ParallelToolState) -> ParallelToolState:
    """실행할 도구 계획"""
    # 실제로는 LLM이 판단
    return {
        "tools_to_call": [
            {"name": "search", "input": "파이썬"},
            {"name": "calculator", "input": "100 * 2"}
        ]
    }


def synthesize(state: ParallelToolState) -> ParallelToolState:
    """결과 종합"""
    results = state["tool_results"]
    return {"final_answer": f"결과: {', '.join(results)}"}
