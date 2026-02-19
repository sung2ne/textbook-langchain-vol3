from langgraph.graph import StateGraph, END
from typing import TypedDict


# 메인 상태
class MainState(TypedDict):
    input_text: str
    output_text: str
    metadata: dict


# 서브그래프 상태 (다른 구조)
class ProcessingState(TypedDict):
    text: str
    word_count: int


def create_text_processor():
    """텍스트 처리 서브그래프"""

    def count_words(state: ProcessingState) -> dict:
        count = len(state["text"].split())
        return {"word_count": count}

    def uppercase(state: ProcessingState) -> dict:
        return {"text": state["text"].upper()}

    subgraph = StateGraph(ProcessingState)
    subgraph.add_node("count", count_words)
    subgraph.add_node("upper", uppercase)

    subgraph.set_entry_point("count")
    subgraph.add_edge("count", "upper")
    subgraph.add_edge("upper", END)

    return subgraph.compile()


# 상태 변환 래퍼
class TextProcessorWrapper:
    def __init__(self):
        self.processor = create_text_processor()

    def __call__(self, state: MainState) -> dict:
        # 메인 → 서브 상태 변환
        sub_state: ProcessingState = {
            "text": state["input_text"],
            "word_count": 0
        }

        # 서브그래프 실행
        result = self.processor.invoke(sub_state)

        # 서브 → 메인 상태 변환
        return {
            "output_text": result["text"],
            "metadata": {"word_count": result["word_count"]}
        }


# 메인 그래프
main_graph = StateGraph(MainState)

main_graph.add_node("process", TextProcessorWrapper())

main_graph.set_entry_point("process")
main_graph.add_edge("process", END)

app = main_graph.compile()

result = app.invoke({
    "input_text": "hello world from langgraph",
    "output_text": "",
    "metadata": {}
})

print(result)
# {'input_text': 'hello world from langgraph',
#  'output_text': 'HELLO WORLD FROM LANGGRAPH',
#  'metadata': {'word_count': 4}}
