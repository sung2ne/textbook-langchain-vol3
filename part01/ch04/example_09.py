executor = AgentExecutor(
    agent=agent,
    tools=tools,
    max_iterations=5,  # 최대 5번 반복
    max_execution_time=30,  # 최대 30초
    early_stopping_method="force"  # 한도에 걸리면 멈춤
)

# early_stopping_method 옵션:
# - "force": 반복을 멈추고 "Agent stopped due to max iterations."를 output으로 돌려줌
# - "generate": 옛 Agent 클래스 전용. 이 에이전트에 주면 한도에 걸릴 때 ValueError
