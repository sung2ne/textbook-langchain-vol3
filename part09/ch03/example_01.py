# 에이전트 기본 설정 (PART 01 Ch 02, langchain-classic 패키지의 구형 API)
from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate

llm = ChatOllama(model="llama3.2", temperature=0)
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use the available tools when needed. Respond in Korean."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])
agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools)


# LangGraph 기본 설정
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

graph = StateGraph(State)
graph.add_node("a", node_a)
graph.add_node("b", node_b)
graph.set_entry_point("a")
graph.add_edge("a", "b")
graph.add_conditional_edges("b", router, {"continue": "a", "end": END})
app = graph.compile(checkpointer=MemorySaver())


# 정적 인터럽트 (b 노드 앞에서 멈췄다가 이어 가기, 디버깅용 중단점)
# 사람 승인 흐름은 Ch 01의 interrupt()·Command(resume=...) 예를 따른다
memory = MemorySaver()
app = graph.compile(
    checkpointer=memory,
    interrupt_before=["b"]
)
config = {"configurable": {"thread_id": "quick-1"}}
result = app.invoke({"messages": [], "current_step": ""}, config)
app.update_state(config, {"messages": ["ok"]})  # State에 있는 키로 넘긴다
result = app.invoke(None, config)
