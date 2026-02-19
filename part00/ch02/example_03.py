# 동적 실행
agent = create_react_agent(llm, tools, prompt)
# 상황에 따라 다른 도구 선택, 반복 가능
result = agent.invoke({"input": "질문"})
