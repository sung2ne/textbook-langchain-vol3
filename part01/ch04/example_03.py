from langchain_core.callbacks import BaseCallbackHandler
from langchain_classic.agents import AgentExecutor
from typing import Any, Dict, List
import json


class DetailedCallbackHandler(BaseCallbackHandler):
    """상세 콜백 핸들러"""

    def __init__(self):
        self.steps = []

    def on_llm_start(self, serialized: Dict, prompts: List[str], **kwargs):
        """LLM 호출 시작"""
        print(f"🤖 LLM 호출")
        print(f"   프롬프트 길이: {len(prompts[0])} chars")

    def on_llm_end(self, response, **kwargs):
        """LLM 호출 완료"""
        text = response.generations[0][0].text
        print(f"🤖 LLM 응답: {text[:100]}...")

    def on_agent_action(self, action, **kwargs):
        """에이전트 행동"""
        print(f"🔧 Action: {action.tool}")
        print(f"   Input: {action.tool_input}")
        self.steps.append({
            "type": "action",
            "tool": action.tool,
            "input": action.tool_input
        })

    def on_tool_start(self, serialized: Dict, input_str: str, **kwargs):
        """도구 실행 시작"""
        print(f"⚙️ 도구 시작: {serialized.get('name', 'unknown')}")

    def on_tool_end(self, output: str, **kwargs):
        """도구 실행 완료"""
        print(f"📤 도구 결과: {output[:200]}")
        self.steps.append({
            "type": "observation",
            "output": output
        })

    def on_agent_finish(self, finish, **kwargs):
        """에이전트 완료"""
        print(f"✅ 완료: {finish.return_values}")

    def on_chain_error(self, error, **kwargs):
        """오류 발생"""
        print(f"❌ 오류: {error}")

    def get_summary(self):
        """실행 요약"""
        return self.steps


# 사용 (콜백은 invoke의 config로 넘김, Ch 02 「콜백으로 모니터링」)
callback = DetailedCallbackHandler()

executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=False
)

result = executor.invoke({"input": "현재 시간은?"}, config={"callbacks": [callback]})

# 요약 출력
print("\n=== 실행 요약 ===")
for step in callback.get_summary():
    print(json.dumps(step, ensure_ascii=False, indent=2))
