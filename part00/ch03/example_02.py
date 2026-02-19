# test_agent.py
from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import Tool
from langchain import hub


def main():
    # LLM
    llm = OllamaLLM(model="llama4")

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

    # 프롬프트 (LangChain Hub에서)
    prompt = hub.pull("hwchase17/react")

    # 에이전트
    agent = create_react_agent(llm, tools, prompt)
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
