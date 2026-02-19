from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from typing import TypedDict, List, Annotated, Literal
from operator import add


class State(TypedDict):
    task: str
    selected_worker: str
    context: str
    worker_result: str


# LLM 설정
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# 슈퍼바이저 프롬프트
supervisor_prompt = ChatPromptTemplate.from_messages([
    ("system", """당신은 작업을 적절한 전문가에게 배분하는 슈퍼바이저입니다.

사용 가능한 전문가:
- researcher: 정보 검색, 조사
- coder: 코드 작성, 프로그래밍
- analyst: 데이터 분석, 통계
- writer: 문서 작성, 콘텐츠

작업을 분석하고 가장 적합한 전문가를 선택하세요.
반드시 다음 중 하나만 응답: researcher, coder, analyst, writer"""),
    ("human", "작업: {task}")
])


def supervisor_node(state: State) -> dict:
    """LLM으로 워커 선택"""
    chain = supervisor_prompt | llm
    result = chain.invoke({"task": state["task"]})
    worker = result.content.strip().lower()

    # 유효성 검사
    valid_workers = ["researcher", "coder", "analyst", "writer"]
    if worker not in valid_workers:
        worker = "researcher"  # 기본값

    return {"selected_worker": worker}


def researcher_node(state: State) -> dict:
    return {"worker_result": f"연구 결과: {state['task']}에 대한 정보를 수집했습니다."}


def coder_node(state: State) -> dict:
    return {"worker_result": f"코드 결과: {state['task']}에 대한 코드를 작성했습니다."}


def analyst_node(state: State) -> dict:
    return {"worker_result": f"분석 결과: {state['task']}에 대한 분석을 완료했습니다."}


def writer_node(state: State) -> dict:
    return {"worker_result": f"작성 결과: {state['task']}에 대한 문서를 작성했습니다."}


def route_worker(state: State) -> str:
    return state["selected_worker"]


graph = StateGraph(State)

graph.add_node("supervisor", supervisor_node)
graph.add_node("researcher", researcher_node)
graph.add_node("coder", coder_node)
graph.add_node("analyst", analyst_node)
graph.add_node("writer", writer_node)

graph.set_entry_point("supervisor")

graph.add_conditional_edges(
    "supervisor",
    route_worker,
    {
        "researcher": "researcher",
        "coder": "coder",
        "analyst": "analyst",
        "writer": "writer"
    }
)

for worker in ["researcher", "coder", "analyst", "writer"]:
    graph.add_edge(worker, END)

app = graph.compile()
