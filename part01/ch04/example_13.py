# 한 단계씩 실행
agent_step = agent.invoke({
    "input": "현재 시간이 몇 시야?",
    "intermediate_steps": []
})
print(agent_step)
