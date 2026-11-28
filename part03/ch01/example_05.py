from langchain_experimental.plan_and_execute import (
    PlanAndExecute,
    load_agent_executor,
    load_chat_planner
)
from langchain_ollama import OllamaLLM


def create_langchain_plan_execute_agent(llm, tools):
    """LangChain Plan-and-Execute 에이전트"""

    # 플래너
    planner = load_chat_planner(llm)

    # 실행기
    executor = load_agent_executor(llm, tools, verbose=True)

    # 에이전트
    agent = PlanAndExecute(
        planner=planner,
        executor=executor,
        verbose=True
    )

    return agent


# 사용
llm = OllamaLLM(model="llama3.2")
agent = create_langchain_plan_execute_agent(llm, tools)

result = agent.invoke({"input": "한국의 GDP와 인구를 검색해서 1인당 GDP를 계산해줘"})
print(result["output"])
