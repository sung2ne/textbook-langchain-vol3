from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import Tool
from langchain_core.prompts import ChatPromptTemplate


def main():
    # LLM (도구 호출을 지원하는 챗 모델)
    llm = ChatOllama(model="llama3.2", temperature=0)

    # 간단한 도구
    def echo(text: str) -> str:
        """입력을 그대로 반환합니다."""
        return f"Echo: {text}"

    tools = [
        Tool(
            name="echo",
            func=echo,
            description="입력 텍스트를 그대로 반환합니다."
        )
    ]

    # 프롬프트
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant. Use the tools when needed. Answer in Korean."),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])

    # 에이전트
    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=5
    )

    # 실행
    result = executor.invoke({"input": "Hello 라고 에코해줘"})
    print(f"\n결과: {result['output']}")


if __name__ == "__main__":
    main()
