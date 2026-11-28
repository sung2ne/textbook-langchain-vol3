from langgraph.types import interrupt, Command


# 사람의 확인을 기다리는 노드 (State·node_a·node_b는 위 LangGraph 블록)
def human_review(state: State) -> dict:
    feedback = interrupt("b를 실행할까요?")  # 여기서 멈춘다
    return {"messages": [f"사람: {feedback}"]}


review_graph = StateGraph(State)
review_graph.add_node("a", node_a)
review_graph.add_node("human_review", human_review)
review_graph.add_node("b", node_b)
review_graph.set_entry_point("a")
review_graph.add_edge("a", "human_review")
review_graph.add_edge("human_review", "b")
review_graph.add_edge("b", END)

app = review_graph.compile(checkpointer=memory)  # 체크포인터 필수
config = {"configurable": {"thread_id": "review-1"}}  # 새 스레드

# 실행 (human_review에서 중단됨)
result = app.invoke(initial_state, config)
print(result["__interrupt__"][0].value)  # b를 실행할까요?
print(app.get_state(config).next)  # ('human_review',)

# 사람의 답을 넘겨 재개 (넘긴 값이 interrupt()의 반환값이 된다)
result = app.invoke(Command(resume="승인합니다"), config)
print(result["messages"])  # ['A 실행됨', '사람: 승인합니다', 'B 실행됨']
