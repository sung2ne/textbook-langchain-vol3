class AdaptivePlanAgent:
    """적응형 계획 에이전트 (실패 시 재계획)"""

    def __init__(self, llm, tools, max_retries=3):
        self.llm = llm
        self.tools = tools
        self.max_retries = max_retries

    def create_plan(self, question: str, failed_steps: list = None) -> list:
        """계획 생성 (이전 실패 고려)"""
        tool_descriptions = "\n".join([f"- {t.name}: {t.description}" for t in self.tools])

        context = ""
        if failed_steps:
            context = f"\n\n이전에 실패한 접근:\n{chr(10).join(failed_steps)}\n위 방법을 피해서 다른 접근을 시도하세요."

        prompt = f"""다음 질문을 해결하기 위한 계획을 세우세요.

도구:
{tool_descriptions}{context}

질문: {question}

계획을 다음 형식으로 작성하세요 (최대 5단계):
1. [도구명] 도구에 넣을 입력
2. [도구명] 도구에 넣을 입력
도구가 필요 없는 단계는 [생각]으로 표시하세요.

계획:"""

        response = self.llm.invoke(prompt)
        lines = [l.strip() for l in response.split("\n") if l.strip() and l.strip()[0].isdigit()]
        return lines[:5]

    def execute_plan(self, plan: list) -> tuple:
        """계획 실행, 실패 시 실패 단계 반환"""
        results = []
        failed = []

        for step in plan:
            try:
                # 도구 추출 및 실행
                tool_match = re.search(r'\[(\w+)\]', step)
                if tool_match:
                    tool_name = tool_match.group(1)
                    for tool in self.tools:
                        if tool.name == tool_name:
                            # 대괄호 뒤의 글을 도구 입력으로 쓴다
                            result = tool.run(step.split("]", 1)[1].strip())
                            if "오류" in result or "실패" in result:
                                failed.append(f"{step} -> {result}")
                            else:
                                results.append(result)
                            break
                else:
                    results.append(step)
            except Exception as e:
                failed.append(f"{step} -> 오류: {e}")

        return results, failed

    def run(self, question: str) -> str:
        """실행 (재시도 포함)"""
        all_failed = []

        for attempt in range(self.max_retries):
            print(f"\n🔄 시도 {attempt + 1}/{self.max_retries}")

            # 계획 생성
            plan = self.create_plan(question, all_failed if all_failed else None)
            print(f"📋 계획: {plan}")

            # 실행
            results, failed = self.execute_plan(plan)

            if not failed:
                # 성공
                return self.summarize(question, results)

            # 실패 기록
            all_failed.extend(failed)
            print(f"❌ 실패: {failed}")

        return f"최대 재시도 횟수 초과. 부분 결과: {results}"

    def summarize(self, question: str, results: list) -> str:
        """결과 요약"""
        prompt = f"""질문: {question}

수집된 정보:
{chr(10).join(str(r) for r in results)}

답변:"""
        return self.llm.invoke(prompt).strip()
