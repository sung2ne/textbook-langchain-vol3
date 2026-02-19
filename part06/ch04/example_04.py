from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict
from operator import add


class BroadcastState(TypedDict):
    announcement: str
    receivers: List[str]
    acknowledgments: Annotated[List[str], add]
    broadcast_complete: bool


def broadcaster(state: BroadcastState) -> dict:
    """브로드캐스터: 메시지 전송"""
    return {"acknowledgments": [f"[방송] '{state['announcement']}'"]}


def receiver_factory(receiver_id: str):
    """수신자 생성"""

    def receiver(state: BroadcastState) -> dict:
        return {
            "acknowledgments": [f"[{receiver_id}] 수신 확인"]
        }

    return receiver


def collect_acks(state: BroadcastState) -> dict:
    """확인 응답 수집"""
    acks = state["acknowledgments"]
    all_received = len([a for a in acks if "수신 확인" in a]) == len(state["receivers"])
    return {"broadcast_complete": all_received}


graph = StateGraph(BroadcastState)

receivers = ["수신자A", "수신자B", "수신자C"]

graph.add_node("broadcast", broadcaster)

for r in receivers:
    graph.add_node(r, receiver_factory(r))

graph.add_node("collect", collect_acks)

graph.set_entry_point("broadcast")

# 브로드캐스트 → 모든 수신자
for r in receivers:
    graph.add_edge("broadcast", r)

# 모든 수신자 → 수집
for r in receivers:
    graph.add_edge(r, "collect")

graph.add_edge("collect", END)

app = graph.compile()

result = app.invoke({
    "announcement": "시스템 점검 예정",
    "receivers": receivers,
    "acknowledgments": [],
    "broadcast_complete": False
})

print("브로드캐스트 결과:")
for ack in result["acknowledgments"]:
    print(f"  {ack}")
print(f"\n전체 수신 완료: {result['broadcast_complete']}")
