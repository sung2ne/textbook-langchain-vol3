from langchain.memory import ConversationBufferWindowMemory


class WindowMemoryAgent:
    """최근 N개 대화만 기억하는 에이전트"""

    def __init__(self, llm, window_size=5):
        self.llm = llm
        self.memory = ConversationBufferWindowMemory(
            k=window_size,
            memory_key="history",
            return_messages=True
        )

    def chat(self, message: str) -> str:
        """대화"""
        history = self.memory.load_memory_variables({})
        history_text = ""
        for msg in history.get("history", []):
            role = "사용자" if msg.type == "human" else "에이전트"
            history_text += f"{role}: {msg.content}\n"

        prompt = f"""최근 대화:
{history_text}

사용자: {message}

에이전트:"""

        response = self.llm.invoke(prompt).strip()

        self.memory.save_context(
            {"input": message},
            {"output": response}
        )

        return response


# 사용
agent = WindowMemoryAgent(llm, window_size=3)

# 여러 대화 후 오래된 것은 잊어버림
for i in range(10):
    response = agent.chat(f"이것은 메시지 {i}입니다")
    print(f"[{i}] 응답: {response[:50]}...")
