from langchain_core.tools import tool
import re


@tool
def calculate(expression: str) -> str:
    """수학 계산을 수행합니다."""
    try:
        # 안전한 문자만 허용
        safe = re.sub(r'[^0-9+\-*/().%\s]', '', expression)
        return str(eval(safe))
    except Exception as e:
        return f"계산 오류: {e}"


class SelfCorrectingToolAgent:
    """도구 오류 자동 수정 에이전트"""

    def __init__(self, llm, tools, max_retries=3):
        self.llm = llm
        self.tools = tools
        self.tool_map = {t.name: t for t in tools}
        self.max_retries = max_retries

    def extract_action(self, response: str) -> tuple:
        """Action과 Input 추출"""
        action_match = re.search(r'Action:\s*(\w+)', response)
        input_match = re.search(r'Action Input:\s*(.+?)(?:\n|$)', response)

        action = action_match.group(1) if action_match else None
        action_input = input_match.group(1).strip() if input_match else None

        return action, action_input

    def fix_tool_input(self, tool_name: str, original_input: str, error: str) -> str:
        """도구 입력 수정"""
        prompt = f"""도구 실행 중 오류가 발생했습니다. 입력을 수정하세요.

도구: {tool_name}
원래 입력: {original_input}
오류: {error}

수정된 입력만 출력하세요:"""

        return self.llm.invoke(prompt).strip()

    def run_tool_with_retry(self, tool_name: str, tool_input: str) -> str:
        """재시도 포함 도구 실행"""
        if tool_name not in self.tool_map:
            return f"도구 '{tool_name}'를 찾을 수 없습니다."

        tool = self.tool_map[tool_name]
        current_input = tool_input

        for attempt in range(self.max_retries):
            result = tool.run(current_input)

            # 성공 확인
            if "오류" not in result and "error" not in result.lower():
                return result

            # 실패 시 수정
            print(f"  ❌ 시도 {attempt + 1} 실패: {result}")
            if attempt < self.max_retries - 1:
                current_input = self.fix_tool_input(tool_name, current_input, result)
                print(f"  🔧 수정된 입력: {current_input}")

        return f"최대 재시도 후 실패: {result}"

    def run(self, question: str) -> str:
        """에이전트 실행"""
        prompt = f"""다음 질문에 답하기 위해 도구를 사용하세요.

사용 가능한 도구:
{chr(10).join([f"- {t.name}: {t.description}" for t in self.tools])}

질문: {question}

형식:
Thought: 생각
Action: 도구명
Action Input: 입력

응답:"""

        response = self.llm.invoke(prompt)
        print(f"🤖 LLM 응답:\n{response}")

        action, action_input = self.extract_action(response)

        if action and action_input:
            print(f"\n🔧 도구 실행: {action}({action_input})")
            result = self.run_tool_with_retry(action, action_input)
            print(f"📤 결과: {result}")

            # 최종 답변 생성
            final_prompt = f"""질문: {question}
도구 결과: {result}

최종 답변:"""
            return self.llm.invoke(final_prompt).strip()

        return response


# 사용
tools = [calculate]
agent = SelfCorrectingToolAgent(llm, tools)

# 모델이 "100, 3.14"처럼 수식이 아닌 입력을 내면 계산 오류가 나고 재시도로 넘어간다
result = agent.run("100을 3.14로 나눈 값은?")
print(f"\n✅ 답변: {result}")
