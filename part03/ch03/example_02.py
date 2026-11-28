from langchain_classic.memory import ConversationSummaryMemory
from langchain_ollama import OllamaLLM


class SummaryMemoryAgent:
    """요약 메모리 에이전트"""

    def __init__(self, llm):
        self.llm = llm
        self.memory = ConversationSummaryMemory(
            llm=llm,
            memory_key="summary"
        )

    def chat(self, message: str) -> str:
        """대화"""
        # 요약 가져오기
        summary = self.memory.load_memory_variables({}).get("summary", "")

        prompt = f"""대화 요약:
{summary}

사용자: {message}

에이전트:"""

        response = self.llm.invoke(prompt).strip()

        # 메모리 업데이트 (자동 요약)
        self.memory.save_context(
            {"input": message},
            {"output": response}
        )

        return response

    def get_summary(self) -> str:
        """현재 요약 반환"""
        return self.memory.load_memory_variables({}).get("summary", "")


# 사용
agent = SummaryMemoryAgent(llm)

# 긴 대화
agent.chat("나는 웹 개발자야")
agent.chat("주로 React를 사용해")
agent.chat("백엔드는 FastAPI로 만들어")
agent.chat("데이터베이스는 PostgreSQL을 써")

print("현재 요약:")
print(agent.get_summary())

# 요약 기반 응답
print(agent.chat("내가 어떤 기술 스택을 사용한다고 했지?"))
