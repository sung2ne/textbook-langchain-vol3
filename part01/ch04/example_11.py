# 실제 프롬프트 확인
formatted = prompt.format(
    tools="\n".join([f"{t.name}: {t.description}" for t in tools]),
    tool_names=", ".join([t.name for t in tools]),
    input="테스트 질문",
    agent_scratchpad=""
)
print(formatted)
