from langgraph.graph import StateGraph, END
from langchain_ollama import OllamaLLM
from langchain_core.tools import tool
from typing import TypedDict, List, Annotated, Literal
from operator import add
import re


# 상태 정의
class AgentState(TypedDict):
    input: str
    agent_outcome: str
    intermediate_steps: Annotated[List[tuple], add]
    final_answer: str


# 도구 정의
@tool
def search(query: str) -> str:
    """웹에서 정보를 검색합니다."""
    return f"'{query}' 검색 결과: 관련 정보입니다."


@tool
def calculator(expression: str) -> str:
    """수학 계산을 수행합니다."""
    try:
        return str(eval(expression))
    except:
        return "계산 오류"


tools = [search, calculator]
tool_map = {t.name: t for t in tools}


# LLM: Observation 줄을 쓰기 전에 생성을 멈춘다
llm = OllamaLLM(model="llama3.2", stop=["\nObservation"])


def create_prompt(state: AgentState) -> str:
    """프롬프트 생성"""
    tool_descriptions = "\n".join([
        f"- {t.name}: {t.description}" for t in tools
    ])

    # 중간 단계 포맷팅
    scratchpad = ""
    for action, observation in state.get("intermediate_steps", []):
        scratchpad += f"Action: {action['tool']}\n"
        scratchpad += f"Action Input: {action['input']}\n"
        scratchpad += f"Observation: {observation}\n"
        scratchpad += "Thought: "

    return f"""Answer the following question using the available tools.

Tools:
{tool_descriptions}

Format:
Thought: your thinking
Action: tool name
Action Input: tool input
Observation: tool result
... (repeat if needed)
Thought: I have the answer
Final Answer: your answer

Question: {state['input']}
Thought: {scratchpad}"""


# 에이전트 노드
def agent_node(state: AgentState) -> AgentState:
    """에이전트 추론"""
    prompt = create_prompt(state)
    response = llm.invoke(prompt)

    return {"agent_outcome": response}


# 도구 실행 노드
def tool_node(state: AgentState) -> AgentState:
    """도구 실행"""
    outcome = state["agent_outcome"]

    # Action 파싱
    action_match = re.search(r'Action:\s*(\w+)', outcome)
    input_match = re.search(r'Action Input:\s*(.+?)(?:\n|$)', outcome)

    if action_match and input_match:
        tool_name = action_match.group(1)
        tool_input = input_match.group(1).strip()

        if tool_name in tool_map:
            result = tool_map[tool_name].run(tool_input)

            return {
                "intermediate_steps": [
                    ({"tool": tool_name, "input": tool_input}, result)
                ]
            }

    return {"intermediate_steps": []}


# 라우팅 함수
def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """계속 여부 판단"""
    outcome = state["agent_outcome"]

    if "Final Answer:" in outcome:
        return "end"

    if "Action:" in outcome:
        return "tools"

    return "end"


# 최종 답변 추출
def extract_answer(state: AgentState) -> AgentState:
    """최종 답변 추출"""
    outcome = state["agent_outcome"]

    if "Final Answer:" in outcome:
        answer = outcome.split("Final Answer:")[-1].strip()
    else:
        answer = outcome

    return {"final_answer": answer}


# 그래프 구성
graph = StateGraph(AgentState)

graph.add_node("agent", agent_node)
graph.add_node("tools", tool_node)
graph.add_node("extract", extract_answer)

graph.set_entry_point("agent")

graph.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        "end": "extract"
    }
)

graph.add_edge("tools", "agent")  # 도구 실행 후 다시 에이전트로
graph.add_edge("extract", END)

app = graph.compile()


# 실행
result = app.invoke({
    "input": "100 곱하기 5는?",
    "agent_outcome": "",
    "intermediate_steps": [],
    "final_answer": ""
})

print(f"답변: {result['final_answer']}")
print(f"중간 단계: {result['intermediate_steps']}")
