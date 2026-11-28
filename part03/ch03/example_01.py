from langchain_classic.memory import ConversationBufferMemory
from langchain_ollama import OllamaLLM


class MemoryAgent:
    """기본 메모리 에이전트"""

    def __init__(self, llm):
        self.llm = llm
        self.memory = ConversationBufferMemory(
            memory_key="history",
            return_messages=True
        )

    def chat(self, message: str) -> str:
        """대화"""
        # 이전 대화 가져오기
        history = self.memory.load_memory_variables({})
        history_text = ""
        if history.get("history"):
            for msg in history["history"]:
                role = "사용자" if msg.type == "human" else "에이전트"
                history_text += f"{role}: {msg.content}\n"

        # 프롬프트 구성
        prompt = f"""다음은 사용자와의 대화입니다.

이전 대화:
{history_text}

사용자: {message}

에이전트:"""

        # 응답 생성
        response = self.llm.invoke(prompt).strip()

        # 메모리에 저장
        self.memory.save_context(
            {"input": message},
            {"output": response}
        )

        return response

    def clear_memory(self):
        """메모리 초기화"""
        self.memory.clear()


# 사용
# num_predict: 한 번에 생성할 최대 토큰 수 (답이 끝없이 이어지는 것을 막음)
llm = OllamaLLM(model="llama3.2", num_predict=512)
agent = MemoryAgent(llm)

print(agent.chat("안녕, 내 이름은 철수야"))
print(agent.chat("내 이름이 뭐라고 했지?"))  # 이전 대화 기억
print(agent.chat("오늘 날씨 좋다"))
print(agent.chat("우리 대화 요약해줘"))
