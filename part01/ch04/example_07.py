executor = AgentExecutor(
    agent=agent,
    tools=tools,
    handle_parsing_errors=True  # 자동 처리
)

# 또는 커스텀 처리
def custom_error_handler(error):
    return f"파싱 오류가 발생했습니다: {error}\n다시 시도해주세요."

executor = AgentExecutor(
    agent=agent,
    tools=tools,
    handle_parsing_errors=custom_error_handler
)
