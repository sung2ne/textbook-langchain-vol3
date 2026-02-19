def simple_node(state: State) -> State:
    """단순 함수 노드"""
    return {"value": state["value"] + 1}


graph.add_node("simple", simple_node)
