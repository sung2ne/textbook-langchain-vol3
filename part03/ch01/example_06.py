import asyncio
from concurrent.futures import ThreadPoolExecutor


class ParallelPlanAgent:
    """병렬 계획 실행 에이전트"""

    def __init__(self, llm, tools, max_workers=3):
        self.llm = llm
        self.tools = tools
        self.tool_map = {t.name: t for t in tools}
        self.max_workers = max_workers

    def create_plan_with_dependencies(self, question: str) -> list:
        """의존성 포함 계획 생성"""
        tool_descriptions = "\n".join([f"- {t.name}: {t.description}" for t in self.tools])
        prompt = f"""질문을 해결하기 위한 계획을 세우세요.
각 단계에 의존하는 이전 단계를 표시하세요.

도구:
{tool_descriptions}

질문: {question}

형식:
1. [도구명] 설명 (의존: 없음)
2. [도구명] 설명 (의존: 없음)
3. [도구명] 설명 (의존: 1, 2)

계획:"""

        response = self.llm.invoke(prompt)

        plan = []
        for line in response.split("\n"):
            if line.strip() and line.strip()[0].isdigit():
                # 의존성 파싱
                deps_match = re.search(r'\(의존:\s*([^)]+)\)', line)
                deps = []
                if deps_match:
                    deps_text = deps_match.group(1)
                    if deps_text.strip() != "없음":
                        deps = [int(d.strip()) for d in deps_text.split(",") if d.strip().isdigit()]

                plan.append({
                    "step": line,
                    "dependencies": deps
                })

        return plan

    def execute_step(self, step: dict, results: dict) -> str:
        """단일 단계 실행"""
        # 의존성 결과 수집
        dep_results = []
        for dep in step["dependencies"]:
            if dep in results:
                dep_results.append(results[dep])

        context = "\n".join(dep_results) if dep_results else ""

        # 도구 실행
        tool_match = re.search(r'\[(\w+)\]', step["step"])
        if tool_match and tool_match.group(1) in self.tool_map:
            tool = self.tool_map[tool_match.group(1)]
            return tool.run(step["step"])

        return step["step"]

    async def run_async(self, question: str) -> str:
        """비동기 병렬 실행"""
        plan = self.create_plan_with_dependencies(question)
        results = {}

        print(f"📋 계획 ({len(plan)}단계):")
        for i, p in enumerate(plan, 1):
            deps = p["dependencies"]
            print(f"  {i}. {p['step']} [deps: {deps}]")

        # 의존성 기반 실행
        completed = set()

        while len(completed) < len(plan):
            # 실행 가능한 단계 찾기
            executable = []
            for i, p in enumerate(plan, 1):
                if i not in completed:
                    if all(d in completed for d in p["dependencies"]):
                        executable.append((i, p))

            if not executable:
                break

            # 병렬 실행
            print(f"\n🔄 병렬 실행: {[e[0] for e in executable]}")

            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = {
                    executor.submit(self.execute_step, p, results): i
                    for i, p in executable
                }

                for future in futures:
                    step_num = futures[future]
                    try:
                        result = future.result()
                        results[step_num] = result
                        completed.add(step_num)
                        print(f"  ✅ 단계 {step_num} 완료")
                    except Exception as e:
                        print(f"  ❌ 단계 {step_num} 실패: {e}")
                        completed.add(step_num)

        # 결과 종합
        return self.summarize(question, list(results.values()))

    def summarize(self, question: str, results: list) -> str:
        """결과 요약"""
        prompt = f"""질문: {question}

결과:
{chr(10).join(str(r) for r in results)}

답변:"""
        return self.llm.invoke(prompt).strip()


# 사용
parallel_agent = ParallelPlanAgent(llm, tools)
result = asyncio.run(parallel_agent.run_async("애플, 구글, 마이크로소프트의 주가를 검색해줘"))
print(result)
