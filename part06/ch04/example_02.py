from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict, Any, Set
from operator import add


class Event:
    """이벤트 클래스"""

    def __init__(self, event_type: str, data: Any, source: str):
        self.event_type = event_type
        self.data = data
        self.source = source


class EventBusState(TypedDict):
    events: List[Dict[str, Any]]
    subscriptions: Dict[str, List[str]]  # event_type -> [subscribers]
    processed: Dict[str, List[str]]  # agent -> [processed event ids]
    task: str


def event_bus(state: EventBusState) -> dict:
    """이벤트 버스: 이벤트 라우팅"""
    events = state["events"]
    subscriptions = state["subscriptions"]

    # 마지막 이벤트 처리
    if events:
        last_event = events[-1]
        event_type = last_event["event_type"]

        # 구독자에게 전달 (이 예제는 구독자 노드를 엣지로 고정했으므로 이벤트를 그대로 넘긴다)
        if event_type in subscriptions:
            subscribers = subscriptions[event_type]
            return {"events": events}

    return {}


def publisher_agent(state: EventBusState) -> dict:
    """이벤트 발행 에이전트"""
    event = {
        "id": f"evt_{len(state['events'])}",
        "event_type": "task_created",
        "data": state["task"],
        "source": "publisher"
    }

    return {"events": state["events"] + [event]}


def subscriber_a(state: EventBusState) -> dict:
    """구독자 A: task_created 이벤트 처리"""
    events = state["events"]
    processed = state["processed"].copy()

    if "subscriber_a" not in processed:
        processed["subscriber_a"] = []

    for event in events:
        if event["event_type"] == "task_created":
            if event["id"] not in processed["subscriber_a"]:
                processed["subscriber_a"].append(event["id"])
                # 처리 후 새 이벤트 발행
                new_event = {
                    "id": f"evt_{len(events)}",
                    "event_type": "task_processed",
                    "data": f"{event['data']} - A 처리 완료",
                    "source": "subscriber_a"
                }
                return {
                    "events": events + [new_event],
                    "processed": processed
                }

    return {"processed": processed}


def subscriber_b(state: EventBusState) -> dict:
    """구독자 B: task_processed 이벤트 처리"""
    events = state["events"]
    processed = state["processed"].copy()

    if "subscriber_b" not in processed:
        processed["subscriber_b"] = []

    for event in events:
        if event["event_type"] == "task_processed":
            if event["id"] not in processed["subscriber_b"]:
                processed["subscriber_b"].append(event["id"])
                new_event = {
                    "id": f"evt_{len(events)}",
                    "event_type": "task_completed",
                    "data": f"{event['data']} - B 완료",
                    "source": "subscriber_b"
                }
                return {
                    "events": events + [new_event],
                    "processed": processed
                }

    return {"processed": processed}


graph = StateGraph(EventBusState)

graph.add_node("publisher", publisher_agent)
graph.add_node("bus", event_bus)
graph.add_node("sub_a", subscriber_a)
graph.add_node("sub_b", subscriber_b)

graph.set_entry_point("publisher")
graph.add_edge("publisher", "bus")
graph.add_edge("bus", "sub_a")
graph.add_edge("sub_a", "sub_b")
graph.add_edge("sub_b", END)

app = graph.compile()

result = app.invoke({
    "events": [],
    "subscriptions": {
        "task_created": ["subscriber_a"],
        "task_processed": ["subscriber_b"]
    },
    "processed": {},
    "task": "데이터 분석"
})

print("이벤트 히스토리:")
for event in result["events"]:
    print(f"  [{event['source']}] {event['event_type']}: {event['data']}")
