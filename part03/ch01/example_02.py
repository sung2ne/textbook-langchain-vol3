import re
from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate


class PlanAndExecuteAgent:
    """계획-실행 에이전트"""

    def __init__(self, llm, tools):
        self.llm = llm
        self.tools = tools
        self.tool_map = {t.name: t for t in tools}

    def create_plan(self, question: str) -> list:
        """계획 생성"""
        tool_descriptions = "\n".join([
            f"- {t.name}: {t.description}" for t in self.tools
        ])

        prompt = f"""다음 질문을 해결하기 위한 계획을 세우세요.

도구:
{tool_descriptions}

질문: {question}

계획 (1-5단계):"""

        response = self.llm.invoke(prompt)
        lines = [l.strip() for l in response.split("\n") if l.strip() and l.strip()[0].isdigit()]
        return lines[:5]

    def execute_step(self, step: str, context: str) -> str:
        """단계 실행"""
        # 도구 추출
        tool_match = re.search(r'\[(\w+)\]', step)
        if tool_match:
            tool_name = tool_match.group(1)
            if tool_name in self.tool_map:
                # 입력 추출
                input_prompt = f"""다음 단계를 실행하기 위한 도구 입력을 생성하세요.

단계: {step}
이전 결과: {context}

'{tool_name}' 도구의 입력값만 출력하세요:"""

                tool_input = self.llm.invoke(input_prompt).strip()
                result = self.tool_map[tool_name].run(tool_input)
                return f"[{tool_name}] 결과: {result}"

        # 도구 없는 단계
        return f"[생각] {step}"

    def run(self, question: str) -> dict:
        """전체 실행"""
        # 1. 계획 생성
        plan = self.create_plan(question)
        print(f"📋 계획 ({len(plan)}단계):")
        for i, step in enumerate(plan, 1):
            print(f"  {i}. {step}")

        # 2. 단계별 실행
        results = []
        context = ""

        print("\n🔄 실행:")
        for i, step in enumerate(plan, 1):
            print(f"  단계 {i}: {step}")
            result = self.execute_step(step, context)
            results.append(result)
            context += f"\n{result}"
            print(f"  → {result}")

        # 3. 결과 종합
        summary_prompt = f"""다음 계획과 실행 결과를 바탕으로 질문에 답하세요.

질문: {question}

실행 결과:
{chr(10).join(results)}

답변:"""

        final_answer = self.llm.invoke(summary_prompt)

        return {
            "question": question,
            "plan": plan,
            "results": results,
            "answer": final_answer.strip()
        }


# 사용
agent = PlanAndExecuteAgent(llm, tools)
result = agent.run("파이썬의 창시자와 그가 태어난 연도를 검색한 후, 현재 나이를 계산해줘")

print("\n✅ 최종 답변:")
print(result["answer"])
