from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Literal


# 상태
class ChatState(TypedDict):
    messages: List[str]
    current_speaker: str


# 노드 함수
def user_input(state: ChatState) -> ChatState:
    """사용자 입력"""
    return {
        "messages": state["messages"] + ["User: 안녕하세요!"],
        "current_speaker": "user"
    }


def bot_response(state: ChatState) -> ChatState:
    """봇 응답"""
    return {
        "messages": state["messages"] + ["Bot: 안녕하세요! 무엇을 도와드릴까요?"],
        "current_speaker": "bot"
    }


def check_continue(state: ChatState) -> Literal["continue", "end"]:
    """대화 계속 여부"""
    if len(state["messages"]) < 4:
        return "continue"
    return "end"


# 그래프 구성
graph = StateGraph(ChatState)

graph.add_node("user", user_input)
graph.add_node("bot", bot_response)

graph.set_entry_point("user")
graph.add_edge("user", "bot")

graph.add_conditional_edges(
    "bot",
    check_continue,
    {
        "continue": "user",
        "end": END
    }
)

app = graph.compile()

# 실행
result = app.invoke({
    "messages": [],
    "current_speaker": ""
})

print("대화 기록:")
for msg in result["messages"]:
    print(f"  {msg}")
