executor = AgentExecutor(
    agent=agent,
    tools=tools,
    max_iterations=5,  # 최대 5번 반복
    max_execution_time=30,  # 최대 30초
    early_stopping_method="generate"  # 조기 종료 시 답변 생성
)

# early_stopping_method 옵션:
# - "force": 즉시 종료, 오류 반환
# - "generate": 현재까지의 정보로 답변 생성
