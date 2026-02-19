from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal
from enum import Enum


class OrderStatus(str, Enum):
    CREATED = "created"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class State(TypedDict):
    order_id: str
    status: str
    event: str  # pay, ship, deliver, cancel
    history: str


def handle_created(state: State) -> dict:
    event = state["event"]

    if event == "pay":
        return {
            "status": OrderStatus.PAID.value,
            "history": state["history"] + " → 결제됨"
        }
    elif event == "cancel":
        return {
            "status": OrderStatus.CANCELLED.value,
            "history": state["history"] + " → 취소됨"
        }

    return state


def handle_paid(state: State) -> dict:
    event = state["event"]

    if event == "ship":
        return {
            "status": OrderStatus.SHIPPED.value,
            "history": state["history"] + " → 배송 시작"
        }
    elif event == "cancel":
        return {
            "status": OrderStatus.CANCELLED.value,
            "history": state["history"] + " → 취소됨(환불)"
        }

    return state


def handle_shipped(state: State) -> dict:
    event = state["event"]

    if event == "deliver":
        return {
            "status": OrderStatus.DELIVERED.value,
            "history": state["history"] + " → 배송 완료"
        }

    return state


def handle_delivered(state: State) -> dict:
    # 최종 상태
    return state


def handle_cancelled(state: State) -> dict:
    # 최종 상태
    return state


def route_by_status(state: State) -> str:
    return state["status"]


graph = StateGraph(State)

graph.add_node(OrderStatus.CREATED.value, handle_created)
graph.add_node(OrderStatus.PAID.value, handle_paid)
graph.add_node(OrderStatus.SHIPPED.value, handle_shipped)
graph.add_node(OrderStatus.DELIVERED.value, handle_delivered)
graph.add_node(OrderStatus.CANCELLED.value, handle_cancelled)

# 동적 라우팅
graph.set_conditional_entry_point(
    route_by_status,
    {
        OrderStatus.CREATED.value: OrderStatus.CREATED.value,
        OrderStatus.PAID.value: OrderStatus.PAID.value,
        OrderStatus.SHIPPED.value: OrderStatus.SHIPPED.value,
        OrderStatus.DELIVERED.value: OrderStatus.DELIVERED.value,
        OrderStatus.CANCELLED.value: OrderStatus.CANCELLED.value,
    }
)

# 모든 상태에서 종료
for status in OrderStatus:
    graph.add_edge(status.value, END)

app = graph.compile()


def process_event(order_state: dict, event: str) -> dict:
    """이벤트 처리"""
    order_state["event"] = event
    return app.invoke(order_state)


# 주문 생성
order = {
    "order_id": "ORD-001",
    "status": OrderStatus.CREATED.value,
    "event": "",
    "history": "주문 생성"
}

# 이벤트 순차 처리
events = ["pay", "ship", "deliver"]

for event in events:
    order = process_event(order, event)
    print(f"이벤트: {event} → 상태: {order['status']}")

print(f"\n최종 이력: {order['history']}")
