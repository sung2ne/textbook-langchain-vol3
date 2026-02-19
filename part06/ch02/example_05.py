from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class State(TypedDict):
    task: str
    results: Annotated[List[str], add]


def create_department_subgraph(dept_name: str, workers: List[str]):
    """부서 서브그래프 생성"""

    class DeptState(TypedDict):
        task: str
        worker_results: Annotated[List[str], add]

    def manager(state: DeptState) -> dict:
        return {"worker_results": [f"{dept_name} 부서장: 작업 배분"]}

    def create_worker(name: str):
        def worker_func(state: DeptState) -> dict:
            return {"worker_results": [f"{name}: 작업 완료"]}
        return worker_func

    sg = StateGraph(DeptState)
    sg.add_node("manager", manager)

    for worker in workers:
        sg.add_node(worker, create_worker(worker))
        sg.add_edge("manager", worker)
        sg.add_edge(worker, END)

    sg.set_entry_point("manager")

    return sg.compile()


# 부서별 서브그래프
tech_dept = create_department_subgraph("기술", ["개발자", "테스터"])
sales_dept = create_department_subgraph("영업", ["영업1팀", "영업2팀"])


class OrgState(TypedDict):
    task: str
    department: str
    results: Annotated[List[str], add]


def ceo(state: OrgState) -> dict:
    task = state["task"].lower()
    if "개발" in task:
        return {"department": "tech", "results": ["CEO: 기술부서 배정"]}
    return {"department": "sales", "results": ["CEO: 영업부서 배정"]}


class TechWrapper:
    def __call__(self, state: OrgState) -> dict:
        result = tech_dept.invoke({"task": state["task"], "worker_results": []})
        return {"results": result["worker_results"]}


class SalesWrapper:
    def __call__(self, state: OrgState) -> dict:
        result = sales_dept.invoke({"task": state["task"], "worker_results": []})
        return {"results": result["worker_results"]}


def route_dept(state: OrgState) -> str:
    return state["department"]


org = StateGraph(OrgState)

org.add_node("ceo", ceo)
org.add_node("tech", TechWrapper())
org.add_node("sales", SalesWrapper())

org.set_entry_point("ceo")

org.add_conditional_edges(
    "ceo",
    route_dept,
    {"tech": "tech", "sales": "sales"}
)

org.add_edge("tech", END)
org.add_edge("sales", END)

app = org.compile()

result = app.invoke({
    "task": "신규 기능 개발",
    "department": "",
    "results": []
})

print("결과:")
for r in result["results"]:
    print(f"  - {r}")
