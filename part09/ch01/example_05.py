# 인터럽트 설정
app = graph.compile(
    checkpointer=memory,
    interrupt_before=["human_review"]  # 이 노드 전에 중단
)

# 실행 (중단됨)
result = app.invoke(initial_state, config)

# 사람의 피드백 반영
app.update_state(config, {
    "human_feedback": "승인합니다"
})

# 실행 재개
result = app.invoke(None, config)
