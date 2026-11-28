from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, List, Annotated, Dict, Any, Optional
from operator import add, or_
from datetime import datetime
from enum import Enum
import uuid


class CommunicationType(str, Enum):
    DIRECT = "direct"
    BROADCAST = "broadcast"
    REQUEST = "request"
    RESPONSE = "response"
    EVENT = "event"


class CommunicationMessage(TypedDict):
    id: str
    type: str
    sender: str
    receivers: List[str]
    content: Any
    timestamp: str
    metadata: Dict[str, Any]


class CommunicationState(TypedDict):
    # 메시지 관리 (워커들이 같은 단계에서 함께 쓰므로 reducer로 합친다)
    message_queue: Annotated[List[CommunicationMessage], add]
    delivered: Annotated[Dict[str, List[str]], or_]  # receiver -> [message_ids], 딕셔너리 병합

    # 에이전트 상태
    agents: List[str]
    agent_status: Dict[str, str]

    # 작업
    task: str
    results: Annotated[List[str], add]

    # 완료 상태
    all_acknowledged: bool


def create_comm_message(
    msg_type: CommunicationType,
    sender: str,
    receivers: List[str],
    content: Any,
    **metadata
) -> CommunicationMessage:
    return {
        "id": f"msg_{uuid.uuid4().hex[:8]}",
        "type": msg_type.value,
        "sender": sender,
        "receivers": receivers,
        "content": content,
        "timestamp": datetime.now().isoformat(),
        "metadata": metadata
    }


def coordinator(state: CommunicationState) -> dict:
    """코디네이터: 작업 배포"""
    agents = state["agents"]

    # 브로드캐스트 메시지
    broadcast = create_comm_message(
        msg_type=CommunicationType.BROADCAST,
        sender="coordinator",
        receivers=agents,
        content=f"새 작업: {state['task']}",
        priority="high"
    )

    return {
        "message_queue": [broadcast],
        "results": ["[코디네이터] 작업 배포 완료"]
    }


def create_worker(agent_name: str):
    """워커 에이전트 생성"""

    def worker(state: CommunicationState) -> dict:
        queue = state["message_queue"]
        delivered = state["delivered"].copy()

        if agent_name not in delivered:
            delivered[agent_name] = []

        # 자신에게 온 메시지 처리
        for msg in queue:
            if agent_name in msg["receivers"] and msg["id"] not in delivered[agent_name]:
                delivered[agent_name].append(msg["id"])

                # 응답 메시지 생성
                response = create_comm_message(
                    msg_type=CommunicationType.RESPONSE,
                    sender=agent_name,
                    receivers=["coordinator"],
                    content=f"'{msg['content']}' 처리 완료",
                    in_reply_to=msg["id"]
                )

                return {
                    "message_queue": [response],  # 새 메시지만 반환 (add가 이어 붙임)
                    "delivered": delivered,
                    "results": [f"[{agent_name}] 작업 수행 완료"]
                }

        return {"delivered": delivered}

    return worker


def aggregator(state: CommunicationState) -> dict:
    """집계자: 결과 수집"""
    queue = state["message_queue"]
    agents = state["agents"]

    # 모든 에이전트의 응답 확인
    responses = [m for m in queue if m["type"] == CommunicationType.RESPONSE.value]
    responding_agents = {m["sender"] for m in responses}

    all_ack = all(agent in responding_agents for agent in agents)

    summary = f"응답: {len(responses)}/{len(agents)} 에이전트"

    return {
        "all_acknowledged": all_ack,
        "results": [f"[집계자] {summary}"]
    }


def finalizer(state: CommunicationState) -> dict:
    """최종 처리"""
    return {
        "results": [f"[시스템] 작업 '{state['task']}' 완료"]
    }


# 그래프 구성
graph = StateGraph(CommunicationState)

agents = ["worker_a", "worker_b", "worker_c"]

# 노드 추가
graph.add_node("coordinator", coordinator)
for agent in agents:
    graph.add_node(agent, create_worker(agent))
graph.add_node("aggregator", aggregator)
graph.add_node("finalizer", finalizer)

# 연결
graph.set_entry_point("coordinator")

# 코디네이터 → 모든 워커 (같은 단계에서 동시에 실행)
for agent in agents:
    graph.add_edge("coordinator", agent)

# 모든 워커 → 집계자
for agent in agents:
    graph.add_edge(agent, "aggregator")

graph.add_edge("aggregator", "finalizer")
graph.add_edge("finalizer", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 실행
config = {"configurable": {"thread_id": "comm-demo"}}

result = app.invoke({
    "message_queue": [],
    "delivered": {},
    "agents": agents,
    "agent_status": {a: "idle" for a in agents},
    "task": "분산 데이터 처리",
    "results": [],
    "all_acknowledged": False
}, config)

print("=== 통신 결과 ===")
print(f"\n작업: {result['task']}")
print(f"전체 응답: {result['all_acknowledged']}")

print("\n메시지 히스토리:")
for msg in result["message_queue"]:
    print(f"  [{msg['type']}] {msg['sender']} → {msg['receivers']}")
    print(f"    내용: {msg['content']}")

print("\n실행 로그:")
for r in result["results"]:
    print(f"  {r}")
