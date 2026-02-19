from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain_community.tools import DuckDuckGoSearchRun
from langchain.prompts import PromptTemplate

# 도구
search = DuckDuckGoSearchRun()
tools = [search]

# 프롬프트
PROMPT = """Answer the following questions using the available tools.

Tools:
{tools}

Format:
Question: the question
Thought: your thinking
Action: tool name from [{tool_names}]
Action Input: input for the tool
Observation: tool result
... (repeat as needed)
Thought: I have the answer
Final Answer: your answer

Question: {input}
Thought: {agent_scratchpad}"""

prompt = PromptTemplate.from_template(PROMPT)

# 에이전트
llm = OllamaLLM(model="llama4")
agent = create_react_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 실행
result = executor.invoke({"input": "2024년 노벨 물리학상 수상자는?"})
print(result["output"])
