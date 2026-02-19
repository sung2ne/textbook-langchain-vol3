from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, Dict
import hashlib


class State(TypedDict):
    query: str
    cache_key: str
    cached_result: Optional[str]
    computed_result: Optional[str]
    from_cache: bool


# 간단한 캐시 (실제로는 Redis 등 사용)
CACHE: Dict[str, str] = {}


def generate_cache_key(state: State) -> dict:
    """캐시 키 생성"""
    key = hashlib.md5(state["query"].encode()).hexdigest()[:8]
    return {"cache_key": key}


def check_cache(state: State) -> dict:
    """캐시 확인"""
    cached = CACHE.get(state["cache_key"])
    if cached:
        return {"cached_result": cached, "from_cache": True}
    return {"cached_result": None, "from_cache": False}


def compute_result(state: State) -> dict:
    """실제 계산"""
    # 비용이 큰 연산 시뮬레이션
    result = f"계산됨: {state['query'].upper()}"
    return {"computed_result": result}


def save_to_cache(state: State) -> dict:
    """캐시에 저장"""
    CACHE[state["cache_key"]] = state["computed_result"]
    return state


def route_cache(state: State):
    if state.get("cached_result"):
        return "hit"
    return "miss"


graph = StateGraph(State)

graph.add_node("key", generate_cache_key)
graph.add_node("check", check_cache)
graph.add_node("compute", compute_result)
graph.add_node("save", save_to_cache)

graph.set_entry_point("key")
graph.add_edge("key", "check")

graph.add_conditional_edges(
    "check",
    route_cache,
    {"hit": END, "miss": "compute"}
)

graph.add_edge("compute", "save")
graph.add_edge("save", END)

app = graph.compile()

# 첫 번째 호출 (캐시 미스)
result1 = app.invoke({
    "query": "hello",
    "cache_key": "",
    "cached_result": None,
    "computed_result": None,
    "from_cache": False
})
print(f"1차: {result1['computed_result']}, 캐시: {result1['from_cache']}")

# 두 번째 호출 (캐시 히트)
result2 = app.invoke({
    "query": "hello",
    "cache_key": "",
    "cached_result": None,
    "computed_result": None,
    "from_cache": False
})
print(f"2차: {result2['cached_result']}, 캐시: {result2['from_cache']}")
