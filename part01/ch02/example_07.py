from langchain.callbacks.base import BaseCallbackHandler


class AgentMonitor(BaseCallbackHandler):
    """에이전트 모니터링"""

    def on_agent_action(self, action, **kwargs):
        print(f"🔧 도구 사용: {action.tool}")
        print(f"   입력: {action.tool_input}")

    def on_agent_finish(self, finish, **kwargs):
        print(f"✅ 완료: {finish.return_values}")

    def on_tool_start(self, tool, input_str, **kwargs):
        print(f"⚙️ 도구 시작: {tool}")

    def on_tool_end(self, output, **kwargs):
        print(f"📤 도구 결과: {output[:100]}...")


# 콜백 적용
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    callbacks=[AgentMonitor()],
    verbose=False  # 기본 출력 끄기
)

result = executor.invoke({"input": "현재 시간 알려줘"})
