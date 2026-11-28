from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.memory import ConversationBufferMemory


@tool
def search(query: str) -> str:
    """웹에서 정보를 검색합니다."""
    return f"'{query}' 검색 결과"


@tool
def calculator(expression: str) -> str:
    """수학 계산을 수행합니다."""
    try:
        return str(eval(expression))
    except:
        return "계산 오류"


def create_agent_with_memory():
    """메모리가 있는 에이전트"""

    llm = ChatOllama(model="llama3.2", temperature=0)
    tools = [search, calculator]

    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True
    )

    # chat_history 자리에 메모리의 이전 대화 메시지가 들어간다
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant with memory. Use the available tools when needed. Respond in Korean."),
        ("placeholder", "{chat_history}"),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        handle_parsing_errors=True
    )

    return executor


# 사용
agent = create_agent_with_memory()

# 연속 대화
result1 = agent.invoke({"input": "100의 제곱근을 계산해줘"})
print(result1["output"])

result2 = agent.invoke({"input": "방금 계산한 값에 2를 곱하면?"})
print(result2["output"])  # 이전 결과 기억

result3 = agent.invoke({"input": "우리가 뭘 계산했지?"})
print(result3["output"])  # 대화 기록 활용
