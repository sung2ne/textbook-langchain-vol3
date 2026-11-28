from langchain_classic.agents import AgentExecutor

executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True  # 실행 과정 출력
)

result = executor.invoke({"input": "10 + 20은?"})
