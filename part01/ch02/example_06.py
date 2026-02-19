executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True  # 파싱 오류 자동 처리
)

# 또는 커스텀 오류 처리
def handle_error(error):
    return f"오류 발생: {error}. 다시 시도하세요."

executor = AgentExecutor(
    agent=agent,
    tools=tools,
    handle_parsing_errors=handle_error
)
