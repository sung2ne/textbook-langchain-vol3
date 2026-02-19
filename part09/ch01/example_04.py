from langgraph.checkpoint.memory import MemorySaver


# 메모리 체크포인터
memory = MemorySaver()

# 그래프에 체크포인터 연결
app = graph.compile(checkpointer=memory)

# 스레드 ID로 상태 관리
config = {"configurable": {"thread_id": "user-1"}}

# 실행 및 상태 저장
result = app.invoke(initial_state, config)

# 상태 조회
state = app.get_state(config)

# 히스토리 조회
history = list(app.get_state_history(config))
