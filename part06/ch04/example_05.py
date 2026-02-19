from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict
from operator import add


class ChannelState(TypedDict):
    channels: Dict[str, List[str]]  # channel_name -> messages
    agent_subscriptions: Dict[str, List[str]]  # agent -> channels
    agent_outputs: Annotated[List[str], add]


def create_channel_agent(agent_name: str, publish_to: str, subscribe_to: List[str]):
    """채널 기반 에이전트 생성"""

    def agent(state: ChannelState) -> dict:
        channels = state["channels"].copy()

        # 구독 채널에서 메시지 읽기
        received = []
        for channel in subscribe_to:
            if channel in channels:
                received.extend(channels[channel])

        # 메시지 처리 및 발행
        if publish_to not in channels:
            channels[publish_to] = []

        output = f"[{agent_name}] 처리: {len(received)}개 수신"
        channels[publish_to] = channels[publish_to] + [f"{agent_name}: 처리 완료"]

        return {
            "channels": channels,
            "agent_outputs": [output]
        }

    return agent


graph = StateGraph(ChannelState)

# 에이전트 정의
graph.add_node("producer", create_channel_agent("생산자", "raw_data", []))
graph.add_node("processor", create_channel_agent("처리자", "processed", ["raw_data"]))
graph.add_node("consumer", create_channel_agent("소비자", "results", ["processed"]))

graph.set_entry_point("producer")
graph.add_edge("producer", "processor")
graph.add_edge("processor", "consumer")
graph.add_edge("consumer", END)

app = graph.compile()

result = app.invoke({
    "channels": {"raw_data": ["초기 데이터"]},
    "agent_subscriptions": {},
    "agent_outputs": []
})

print("채널 상태:")
for channel, messages in result["channels"].items():
    print(f"  {channel}: {messages}")

print("\n에이전트 출력:")
for output in result["agent_outputs"]:
    print(f"  {output}")
