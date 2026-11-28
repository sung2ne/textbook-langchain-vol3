from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class ParallelState(TypedDict):
    input_text: str
    analysis_results: Annotated[List[str], add]


def start_analysis(state: ParallelState) -> dict:
    """분석 시작"""
    return {}  # 바꿀 필드가 없으면 빈 dict를 돌려준다


def sentiment_analysis(state: ParallelState) -> dict:
    """감성 분석"""
    return {"analysis_results": ["sentiment: positive"]}


def keyword_extraction(state: ParallelState) -> dict:
    """키워드 추출"""
    return {"analysis_results": ["keywords: AI, NLP"]}


def summary_generation(state: ParallelState) -> dict:
    """요약 생성"""
    return {"analysis_results": ["summary: 텍스트 분석"]}


def merge_results(state: ParallelState) -> dict:
    """결과 병합"""
    # 세 결과는 리듀서(add)가 이미 합쳐 두었다.
    # 여기서 return state 를 하면 리스트가 한 번 더 더해져 6개가 된다.
    return {}


# 그래프
graph = StateGraph(ParallelState)

graph.add_node("start", start_analysis)
graph.add_node("sentiment", sentiment_analysis)
graph.add_node("keywords", keyword_extraction)
graph.add_node("summary", summary_generation)
graph.add_node("merge", merge_results)

graph.set_entry_point("start")

# 병렬 분기
graph.add_edge("start", "sentiment")
graph.add_edge("start", "keywords")
graph.add_edge("start", "summary")

# 합류
graph.add_edge("sentiment", "merge")
graph.add_edge("keywords", "merge")
graph.add_edge("summary", "merge")

graph.add_edge("merge", END)

app = graph.compile()

result = app.invoke({
    "input_text": "AI 기술이 발전하고 있습니다.",
    "analysis_results": []
})
print(result["analysis_results"])
# ['keywords: AI, NLP', 'sentiment: positive', 'summary: 텍스트 분석']
