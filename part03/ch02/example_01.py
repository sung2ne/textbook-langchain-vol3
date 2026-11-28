from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate


class ReflectionAgent:
    """반성 기반 자기 수정 에이전트"""

    def __init__(self, llm, max_iterations=3):
        self.llm = llm
        self.max_iterations = max_iterations

    def generate(self, question: str) -> str:
        """초기 답변 생성"""
        prompt = f"""다음 질문에 답하세요.

질문: {question}

답변:"""
        return self.llm.invoke(prompt).strip()

    def reflect(self, question: str, answer: str) -> dict:
        """답변 검토"""
        prompt = f"""다음 답변을 검토하세요.

질문: {question}
답변: {answer}

검토 항목:
1. 정확성: 사실에 맞는가?
2. 완전성: 질문에 충분히 답했는가?
3. 명확성: 이해하기 쉬운가?

다음 형식으로 응답하세요:
점수: (1-10)
문제점: (있다면)
개선 제안: (있다면)

검토:"""

        response = self.llm.invoke(prompt)

        # 파싱
        score = 5
        issues = []
        suggestions = []

        for line in response.split("\n"):
            if "점수:" in line:
                try:
                    score = int(line.split(":")[-1].strip().split("/")[0])
                except:
                    pass
            elif "문제점:" in line:
                issues.append(line.split(":")[-1].strip())
            elif "개선" in line:
                suggestions.append(line.split(":")[-1].strip())

        return {
            "score": score,
            "issues": issues,
            "suggestions": suggestions,
            "needs_improvement": score < 8
        }

    def improve(self, question: str, answer: str, feedback: dict) -> str:
        """답변 개선"""
        prompt = f"""다음 피드백을 반영하여 답변을 개선하세요.

질문: {question}
기존 답변: {answer}

피드백:
- 문제점: {', '.join(feedback['issues'])}
- 개선 제안: {', '.join(feedback['suggestions'])}

개선된 답변:"""

        return self.llm.invoke(prompt).strip()

    def run(self, question: str) -> dict:
        """전체 실행"""
        history = []

        # 초기 답변
        answer = self.generate(question)
        history.append({"type": "generate", "content": answer})
        print(f"📝 초안: {answer[:100]}...")

        # 반복 개선
        for i in range(self.max_iterations):
            # 검토
            feedback = self.reflect(question, answer)
            history.append({"type": "reflect", "content": feedback})
            print(f"\n🔍 검토 {i+1}: 점수 {feedback['score']}/10")

            if not feedback["needs_improvement"]:
                print("✅ 충분히 좋음")
                break

            # 개선
            print(f"   문제: {feedback['issues']}")
            answer = self.improve(question, answer, feedback)
            history.append({"type": "improve", "content": answer})
            print(f"📝 개선: {answer[:100]}...")

        return {
            "question": question,
            "answer": answer,
            "iterations": len([h for h in history if h["type"] == "reflect"]),
            "history": history
        }


# 사용
llm = OllamaLLM(model="llama3.2")
agent = ReflectionAgent(llm)

result = agent.run("머신러닝과 딥러닝의 차이점을 설명해주세요")
print(f"\n✅ 최종 답변:\n{result['answer']}")
print(f"반복 횟수: {result['iterations']}")
