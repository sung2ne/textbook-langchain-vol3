from langchain.agents import load_tools

# 사용 가능한 도구 로드
# 일부 도구는 API 키 필요
tool_names = ["wikipedia", "llm-math"]

llm = OllamaLLM(model="llama4")
tools = load_tools(tool_names, llm=llm)

print([t.name for t in tools])
