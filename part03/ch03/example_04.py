from langchain_classic.memory import ConversationEntityMemory


class EntityMemoryAgent:
    """엔티티 기반 메모리 에이전트"""

    def __init__(self, llm):
        self.llm = llm
        self.memory = ConversationEntityMemory(llm=llm)

    def chat(self, message: str) -> str:
        """대화"""
        # 엔티티 정보 가져오기
        entities = self.memory.load_memory_variables({"input": message})
        entity_info = entities.get("entities", "")
        history = entities.get("history", "")

        prompt = f"""엔티티 정보:
{entity_info}

대화 기록:
{history}

사용자: {message}

에이전트:"""

        response = self.llm.invoke(prompt).strip()

        self.memory.save_context(
            {"input": message},
            {"output": response}
        )

        return response

    def get_entities(self) -> dict:
        """저장된 엔티티 반환"""
        return self.memory.entity_store.store


# 사용
agent = EntityMemoryAgent(llm)

agent.chat("철수는 25살이고 개발자야")
agent.chat("영희는 철수의 동료이고 디자이너야")
agent.chat("철수와 영희는 같은 회사에서 일해")

print("저장된 엔티티:")
print(agent.get_entities())

# 엔티티 기반 질문
print(agent.chat("철수의 직업은 뭐야?"))
print(agent.chat("영희와 철수의 관계는?"))
