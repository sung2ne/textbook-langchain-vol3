from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict, Any
from operator import add
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Message:
    """에이전트 간 메시지"""
    sender: str
    receiver: str
    content: str
    timestamp: str
    msg_type: str = "default"


class MessageState(TypedDict):
    messages: List[Dict[str, Any]]
    inbox: Dict[str, List[Dict[str, Any]]]
    current_agent: str
    task: str


def create_message(sender: str, receiver: str, content: str, msg_type: str = "default") -> Dict:
    return {
        "sender": sender,
        "receiver": receiver,
        "content": content,
        "timestamp": datetime.now().isoformat(),
        "msg_type": msg_type
    }


def agent_a(state: MessageState) -> dict:
    """에이전트 A: 작업 요청 전송"""
    msg = create_message(
        sender="agent_a",
        receiver="agent_b",
        content=f"'{state['task']}' 작업 요청합니다.",
        msg_type="request"
    )

    messages = state["messages"] + [msg]

    # B의 인박스에 추가
    inbox = state["inbox"].copy()
    if "agent_b" not in inbox:
        inbox["agent_b"] = []
    inbox["agent_b"] = inbox["agent_b"] + [msg]

    return {
        "messages": messages,
        "inbox": inbox,
        "current_agent": "agent_b"
    }


def agent_b(state: MessageState) -> dict:
    """에이전트 B: 메시지 처리 및 응답"""
    my_inbox = state["inbox"].get("agent_b", [])

    if my_inbox:
        # 메시지 처리
        request = my_inbox[-1]
        response = create_message(
            sender="agent_b",
            receiver="agent_a",
            content=f"'{request['content']}' 처리 완료했습니다.",
            msg_type="response"
        )

        messages = state["messages"] + [response]

        # A의 인박스에 응답 추가
        inbox = state["inbox"].copy()
        if "agent_a" not in inbox:
            inbox["agent_a"] = []
        inbox["agent_a"] = inbox["agent_a"] + [response]

        return {
            "messages": messages,
            "inbox": inbox,
            "current_agent": "agent_a"
        }

    return {"current_agent": "end"}


def check_completion(state: MessageState) -> dict:
    """완료 확인"""
    a_inbox = state["inbox"].get("agent_a", [])

    # A가 응답을 받았는지 확인
    responses = [m for m in a_inbox if m["msg_type"] == "response"]
    if responses:
        return {"current_agent": "end"}

    return {"current_agent": "agent_a"}


def route_agent(state: MessageState) -> str:
    return state["current_agent"]


graph = StateGraph(MessageState)

graph.add_node("agent_a", agent_a)
graph.add_node("agent_b", agent_b)
graph.add_node("check", check_completion)

graph.set_entry_point("agent_a")

graph.add_edge("agent_a", "agent_b")
graph.add_edge("agent_b", "check")

graph.add_conditional_edges(
    "check",
    route_agent,
    {"agent_a": "agent_a", "end": END}
)

app = graph.compile()

result = app.invoke({
    "messages": [],
    "inbox": {},
    "current_agent": "",
    "task": "보고서 작성"
})

print("메시지 히스토리:")
for msg in result["messages"]:
    print(f"  [{msg['sender']} → {msg['receiver']}] {msg['content']}")
