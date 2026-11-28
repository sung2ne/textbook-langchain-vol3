graph = StateGraph(State)  # 노드 종류를 보여 줄 새 그래프


def simple_node(state: State) -> State:
    """단순 함수 노드"""
    return {"value": state["value"] + 1}


graph.add_node("simple", simple_node)
