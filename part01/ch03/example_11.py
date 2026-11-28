from langchain_community.agent_toolkits.load_tools import load_tools
from langchain_ollama import OllamaLLM

# 사용 가능한 도구 로드
# 일부 도구는 API 키 필요
tool_names = ["wikipedia", "llm-math"]

llm = OllamaLLM(model="llama3.2")
tools = load_tools(tool_names, llm=llm)

print([t.name for t in tools])  # ['wikipedia', 'Calculator']
