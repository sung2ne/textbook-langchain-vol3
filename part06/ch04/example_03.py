from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict, Any, Optional
from operator import add
import uuid


class RequestResponse(TypedDict):
    request_id: str
    requester: str
    responder: str
    request_data: str
    response_data: Optional[str]
    status: str  # pending, completed, failed


class ReqResState(TypedDict):
    requests: Dict[str, Dict[str, Any]]
    current_request_id: str
    task: str
    final_result: str


def client_agent(state: ReqResState) -> dict:
    """클라이언트: 요청 생성"""
    request_id = str(uuid.uuid4())[:8]

    request = {
        "request_id": request_id,
        "requester": "client",
        "responder": "server",
        "request_data": state["task"],
        "response_data": None,
        "status": "pending"
    }

    requests = state["requests"].copy()
    requests[request_id] = request

    return {
        "requests": requests,
        "current_request_id": request_id
    }


def server_agent(state: ReqResState) -> dict:
    """서버: 요청 처리 및 응답"""
    request_id = state["current_request_id"]
    requests = state["requests"].copy()

    if request_id in requests:
        request = requests[request_id]

        # 요청 처리
        response_data = f"'{request['request_data']}' 처리 완료"

        requests[request_id] = {
            **request,
            "response_data": response_data,
            "status": "completed"
        }

    return {"requests": requests}


def client_receive(state: ReqResState) -> dict:
    """클라이언트: 응답 수신"""
    request_id = state["current_request_id"]
    request = state["requests"].get(request_id, {})

    if request.get("status") == "completed":
        return {"final_result": request["response_data"]}

    return {"final_result": "응답 대기 중"}


graph = StateGraph(ReqResState)

graph.add_node("client_send", client_agent)
graph.add_node("server", server_agent)
graph.add_node("client_receive", client_receive)

graph.set_entry_point("client_send")
graph.add_edge("client_send", "server")
graph.add_edge("server", "client_receive")
graph.add_edge("client_receive", END)

app = graph.compile()

result = app.invoke({
    "requests": {},
    "current_request_id": "",
    "task": "사용자 데이터 조회",
    "final_result": ""
})

print(f"요청: {result['task']}")
print(f"응답: {result['final_result']}")
