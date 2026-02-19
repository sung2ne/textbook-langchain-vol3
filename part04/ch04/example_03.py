from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Literal
from operator import add


class MemoryAgentState(TypedDict):
    input: str
    chat_history: Annotated[List[dict], add]
    agent_outcome: str
    intermediate_steps: Annotated[List[tuple], add]
    final_answer: str


def create_memory_prompt(state: MemoryAgentState) -> str:
    """메모리 포함 프롬프트"""
    tool_descriptions = "\n".join([
        f"- {t.name}: {t.description}" for t in tools
    ])

    # 대화 기록
    history = ""
    for msg in state.get("chat_history", [])[-5:]:  # 최근 5개
        role = msg.get("role", "user")
        content = msg.get("content", "")
        history += f"{role}: {content}\n"

    # 중간 단계
    scratchpad = ""
    for action, observation in state.get("intermediate_steps", []):
        scratchpad += f"Action: {action['tool']}\n"
        scratchpad += f"Action Input: {action['input']}\n"
        scratchpad += f"Observation: {observation}\n"
        scratchpad += "Thought: "

    return f"""You are a helpful assistant with memory.

Chat History:
{history}

Tools:
{tool_descriptions}

Format:
Thought: ...
Action: tool name
Action Input: input
Observation: result
...
Final Answer: answer

Question: {state['input']}
Thought: {scratchpad}"""


def memory_agent_node(state: MemoryAgentState) -> MemoryAgentState:
    """메모리 에이전트"""
    prompt = create_memory_prompt(state)
    response = llm.invoke(prompt)
    return {"agent_outcome": response}


def save_to_memory(state: MemoryAgentState) -> MemoryAgentState:
    """대화 기록 저장"""
    return {
        "chat_history": [
            {"role": "user", "content": state["input"]},
            {"role": "assistant", "content": state["final_answer"]}
        ]
    }


# 그래프 구성
memory_graph = StateGraph(MemoryAgentState)

memory_graph.add_node("agent", memory_agent_node)
memory_graph.add_node("tools", tool_node)
memory_graph.add_node("extract", extract_answer)
memory_graph.add_node("save", save_to_memory)

memory_graph.set_entry_point("agent")

memory_graph.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        "end": "extract"
    }
)

memory_graph.add_edge("tools", "agent")
memory_graph.add_edge("extract", "save")
memory_graph.add_edge("save", END)

memory_app = memory_graph.compile()


# 연속 대화
state = {
    "input": "",
    "chat_history": [],
    "agent_outcome": "",
    "intermediate_steps": [],
    "final_answer": ""
}

questions = [
    "안녕, 내 이름은 철수야",
    "100 더하기 50 계산해줘",
    "내 이름이 뭐라고 했지?"
]

for q in questions:
    state["input"] = q
    state["intermediate_steps"] = []
    state["agent_outcome"] = ""
    state["final_answer"] = ""

    result = memory_app.invoke(state)

    print(f"Q: {q}")
    print(f"A: {result['final_answer']}")
    print("-" * 40)

    # 다음 대화를 위해 상태 업데이트
    state["chat_history"] = result["chat_history"]
