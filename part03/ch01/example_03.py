class PlanAndSolveAgent:
    """Plan-and-Solve 에이전트"""

    def __init__(self, llm, tools):
        self.llm = llm
        self.tools = tools

    def plan(self, question: str) -> list:
        """작업 분해"""
        prompt = f"""다음 질문을 해결하기 위해 필요한 하위 질문들을 나열하세요.

질문: {question}

하위 질문 (1-4개):
1."""

        response = self.llm.invoke(prompt)
        sub_questions = []
        for line in response.split("\n"):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith("-")):
                # 번호 제거
                text = re.sub(r'^[\d\.\-\s]+', '', line).strip()
                if text:
                    sub_questions.append(text)

        return sub_questions[:4]

    def solve(self, sub_question: str) -> str:
        """하위 질문 해결"""
        tool_descriptions = ", ".join([t.name for t in self.tools])

        prompt = f"""도구를 사용하여 다음 질문에 답하세요.

사용 가능한 도구: {tool_descriptions}

질문: {sub_question}

다음 형식으로 답하세요:
Action: [도구명]
Input: [입력값]
또는
Answer: [직접 답변]

응답:"""

        response = self.llm.invoke(prompt)

        # Action 파싱
        if "Action:" in response:
            action_match = re.search(r'Action:\s*(\w+)', response)
            input_match = re.search(r'Input:\s*(.+)', response)

            if action_match:
                tool_name = action_match.group(1)
                tool_input = input_match.group(1).strip() if input_match else sub_question

                for tool in self.tools:
                    if tool.name == tool_name:
                        return tool.run(tool_input)

        # Answer 파싱
        if "Answer:" in response:
            answer_match = re.search(r'Answer:\s*(.+)', response, re.DOTALL)
            if answer_match:
                return answer_match.group(1).strip()

        return response.strip()

    def synthesize(self, question: str, sub_results: list) -> str:
        """결과 종합"""
        results_text = "\n".join([
            f"- {q}: {a}" for q, a in sub_results
        ])

        prompt = f"""다음 정보를 바탕으로 질문에 답하세요.

질문: {question}

수집된 정보:
{results_text}

종합 답변:"""

        return self.llm.invoke(prompt).strip()

    def run(self, question: str) -> str:
        """전체 실행"""
        # Plan
        sub_questions = self.plan(question)
        print(f"📋 하위 질문 ({len(sub_questions)}개):")
        for i, sq in enumerate(sub_questions, 1):
            print(f"  {i}. {sq}")

        # Solve
        sub_results = []
        print("\n🔄 해결:")
        for sq in sub_questions:
            answer = self.solve(sq)
            sub_results.append((sq, answer))
            print(f"  Q: {sq}")
            print(f"  A: {answer[:100]}...")

        # Synthesize
        final = self.synthesize(question, sub_results)
        print(f"\n✅ 최종 답변:\n{final}")

        return final


# 사용
ps_agent = PlanAndSolveAgent(llm, tools)
ps_agent.run("애플과 마이크로소프트의 시가총액을 비교해줘")
