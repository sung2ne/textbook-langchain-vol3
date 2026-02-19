class ProcessorNode:
    """클래스 기반 노드"""

    def __init__(self, multiplier: int):
        self.multiplier = multiplier

    def __call__(self, state: State) -> State:
        return {"value": state["value"] * self.multiplier}


# 사용
processor = ProcessorNode(multiplier=3)
graph.add_node("processor", processor)
