# LangChain 에이전트 (기존)
from langchain.agents import AgentExecutor

executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True
)
result = executor.invoke({"input": "질문"})


# LangGraph (새로운 방식)
from langgraph.graph import StateGraph

graph = StateGraph(State)
graph.add_node("agent", agent_node)
graph.add_node("tools", tool_node)
graph.add_conditional_edges("agent", should_use_tool, {...})

app = graph.compile()
result = app.invoke({"input": "질문"})
