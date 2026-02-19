from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import tool
from langchain.prompts import PromptTemplate
from langchain.callbacks.base import BaseCallbackHandler
import time
import json


class DebugCallbackHandler(BaseCallbackHandler):
    """디버깅용 콜백"""

    def __init__(self):
        self.log = []

    def on_agent_action(self, action, **kwargs):
        self.log.append({
            "time": time.time(),
            "event": "action",
            "tool": action.tool,
            "input": str(action.tool_input)
        })

    def on_tool_end(self, output, **kwargs):
        self.log.append({
            "time": time.time(),
            "event": "observation",
            "output": str(output)[:200]
        })

    def save_log(self, filename: str):
        with open(filename, "w") as f:
            json.dump(self.log, f, indent=2)


@tool
def debug_search(query: str) -> str:
    """검색 (디버그용)"""
    print(f"[DEBUG] 검색 호출: {query}")
    return f"'{query}' 검색 결과입니다."


# 에이전트 설정
llm = OllamaLLM(model="llama4")
tools = [debug_search]

PROMPT = """..."""  # 프롬프트
prompt = PromptTemplate.from_template(PROMPT)

agent = create_react_agent(llm, tools, prompt)

debug_callback = DebugCallbackHandler()

executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    callbacks=[debug_callback],
    max_iterations=3,
    handle_parsing_errors=True,
    return_intermediate_steps=True
)

# 실행
result = executor.invoke({"input": "파이썬 검색해줘"})

# 로그 저장
debug_callback.save_log("agent_debug.json")

# 결과 분석
print("\n=== 결과 분석 ===")
print(f"최종 답변: {result['output']}")
print(f"중간 단계: {len(result.get('intermediate_steps', []))}개")
