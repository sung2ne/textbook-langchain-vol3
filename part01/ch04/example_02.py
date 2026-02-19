executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    return_intermediate_steps=True  # 중간 단계 반환
)

result = executor.invoke({"input": "파이썬 버전 검색해줘"})

# 중간 단계 확인
for step in result["intermediate_steps"]:
    action, observation = step
    print(f"도구: {action.tool}")
    print(f"입력: {action.tool_input}")
    print(f"결과: {observation[:100]}...")
    print("-" * 40)

print(f"최종 답변: {result['output']}")
