class CriticAgent:
    """비평가 에이전트"""

    def __init__(self, llm):
        self.llm = llm

    def generate(self, question: str) -> str:
        """답변 생성"""
        return self.llm.invoke(f"질문: {question}\n답변:").strip()

    def critique(self, question: str, answer: str) -> str:
        """비평"""
        prompt = f"""다음 답변을 비평하세요. 장점과 단점을 분석하고 개선점을 제시하세요.

질문: {question}
답변: {answer}

비평:"""
        return self.llm.invoke(prompt).strip()

    def revise(self, question: str, answer: str, critique: str) -> str:
        """수정"""
        prompt = f"""비평을 반영하여 답변을 수정하세요.

질문: {question}
원래 답변: {answer}
비평: {critique}

수정된 답변:"""
        return self.llm.invoke(prompt).strip()

    def run(self, question: str, rounds=2) -> str:
        """실행"""
        answer = self.generate(question)
        print(f"📝 초안: {answer[:100]}...")

        for i in range(rounds):
            critique = self.critique(question, answer)
            print(f"\n🔍 비평 {i + 1}:\n{critique[:200]}...")

            answer = self.revise(question, answer, critique)
            print(f"\n📝 수정 {i + 1}: {answer[:100]}...")

        return answer


# 사용
agent = CriticAgent(llm)
result = agent.run("좋은 코드를 작성하는 방법에 대해 설명해주세요", rounds=2)
print(f"\n✅ 최종:\n{result}")
