from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.callbacks import BaseCallbackHandler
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
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.log, f, ensure_ascii=False, indent=2)


@tool
def debug_search(query: str) -> str:
    """검색 (디버그용)"""
    print(f"[DEBUG] 검색 호출: {query}")
    return f"'{query}' 검색 결과입니다."


# 에이전트 설정
llm = ChatOllama(model="llama3.2", temperature=0)
tools = [debug_search]

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use the tools when needed. Answer in Korean."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

agent = create_tool_calling_agent(llm, tools, prompt)

debug_callback = DebugCallbackHandler()

executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=3,
    handle_parsing_errors=True,
    return_intermediate_steps=True
)

# 실행 (콜백은 config로 넘겨야 도구 이벤트까지 받음)
result = executor.invoke(
    {"input": "파이썬 검색해줘"},
    config={"callbacks": [debug_callback]}
)

# 로그 저장
debug_callback.save_log("agent_debug.json")

# 결과 분석
print("\n=== 결과 분석 ===")
print(f"최종 답변: {result['output']}")
print(f"중간 단계: {len(result.get('intermediate_steps', []))}개")
