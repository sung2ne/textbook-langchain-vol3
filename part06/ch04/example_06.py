from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict, Any, Optional
from operator import add
from enum import Enum
import uuid


class MessageType(str, Enum):
    REQUEST = "request"
    RESPONSE = "response"
    ACK = "ack"
    ERROR = "error"


class ProtocolMessage(TypedDict):
    msg_id: str
    msg_type: str
    sender: str
    receiver: str
    payload: Any
    in_reply_to: Optional[str]


class ProtocolState(TypedDict):
    messages: List[ProtocolMessage]
    pending_requests: Dict[str, ProtocolMessage]
    completed: bool
    error: Optional[str]


def create_message(
    msg_type: str,
    sender: str,
    receiver: str,
    payload: Any,
    in_reply_to: Optional[str] = None
) -> ProtocolMessage:
    return {
        "msg_id": f"msg_{uuid.uuid4().hex[:8]}",  # 메시지마다 고유한 ID
        "msg_type": msg_type,
        "sender": sender,
        "receiver": receiver,
        "payload": payload,
        "in_reply_to": in_reply_to
    }


def initiator(state: ProtocolState) -> dict:
    """프로토콜 시작"""
    request = create_message(
        msg_type=MessageType.REQUEST.value,
        sender="initiator",
        receiver="responder",
        payload="데이터 요청"
    )

    pending = state["pending_requests"].copy()
    pending[request["msg_id"]] = request

    return {
        "messages": state["messages"] + [request],
        "pending_requests": pending
    }


def responder(state: ProtocolState) -> dict:
    """요청 처리 및 응답"""
    messages = state["messages"]
    pending = state["pending_requests"]

    # 마지막 요청 찾기
    requests = [m for m in messages if m["msg_type"] == MessageType.REQUEST.value]

    if requests:
        request = requests[-1]

        # ACK 전송
        ack = create_message(
            msg_type=MessageType.ACK.value,
            sender="responder",
            receiver="initiator",
            payload="요청 수신 확인",
            in_reply_to=request["msg_id"]
        )

        # 응답 전송
        response = create_message(
            msg_type=MessageType.RESPONSE.value,
            sender="responder",
            receiver="initiator",
            payload=f"'{request['payload']}' 처리 결과",
            in_reply_to=request["msg_id"]
        )

        return {
            "messages": messages + [ack, response]
        }

    return {}


def verify_completion(state: ProtocolState) -> dict:
    """프로토콜 완료 확인"""
    messages = state["messages"]
    pending = state["pending_requests"]

    for msg_id in pending:
        # 응답이 있는지 확인
        responses = [m for m in messages
                     if m["msg_type"] == MessageType.RESPONSE.value
                     and m.get("in_reply_to") == msg_id]

        if responses:
            return {"completed": True}

    return {"completed": False, "error": "응답 없음"}


graph = StateGraph(ProtocolState)

graph.add_node("initiator", initiator)
graph.add_node("responder", responder)
graph.add_node("verify", verify_completion)

graph.set_entry_point("initiator")
graph.add_edge("initiator", "responder")
graph.add_edge("responder", "verify")
graph.add_edge("verify", END)

app = graph.compile()

result = app.invoke({
    "messages": [],
    "pending_requests": {},
    "completed": False,
    "error": None
})

print("프로토콜 메시지:")
for msg in result["messages"]:
    print(f"  [{msg['msg_type']}] {msg['sender']} → {msg['receiver']}: {msg['payload']}")

print(f"\n완료: {result['completed']}")
