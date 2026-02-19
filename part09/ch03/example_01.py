# 에이전트 기본 설정
from langchain_openai import ChatOpenAI
from langchain.agents import create_react_agent, AgentExecutor
from langchain import hub

llm = ChatOpenAI(model="gpt-4o-mini")
prompt = hub.pull("hwchase17/react")
agent = create_react_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools)


# LangGraph 기본 설정
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

graph = StateGraph(State)
graph.add_node("name", node_func)
graph.set_entry_point("name")
graph.add_edge("a", "b")
app = graph.compile(checkpointer=MemorySaver())


# 휴먼인더루프
app = graph.compile(
    checkpointer=memory,
    interrupt_before=["review"]
)
result = app.invoke(state, config)
app.update_state(config, {"feedback": "ok"})
result = app.invoke(None, config)
