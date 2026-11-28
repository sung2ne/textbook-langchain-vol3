def format_tools(tools: dict) -> str:
    """도구 이름과 설명(docstring)을 한 줄씩 나열"""
    return "\n".join(f"{name}: {func.__doc__}" for name, func in tools.items())


def run_agent(question: str, tools: dict, llm, max_iterations: int = 10):
    """에이전트 실행 (수동 구현)"""
    scratchpad = ""

    for i in range(max_iterations):
        # 프롬프트 구성
        prompt = REACT_PROMPT.format(
            tools=format_tools(tools),
            tool_names=", ".join(tools.keys()),
            input=question,
            agent_scratchpad=scratchpad
        )

        # LLM 호출 (Observation을 쓰기 전에 멈추게 함)
        response = llm.invoke(prompt, stop=["\nObservation"])

        # Final Answer 확인
        if "Final Answer:" in response:
            final = response.split("Final Answer:")[-1].strip()
            return final

        # Action 파싱
        action, action_input = parse_action(response)

        if action and action in tools:
            # 도구 실행
            observation = tools[action](action_input)
        else:
            # 없는 도구 이름이면 그 사실을 관찰로 알려 줌
            observation = f"{action}은(는) 없는 도구입니다. [{', '.join(tools.keys())}] 중에서 고르세요."

        # scratchpad 업데이트
        scratchpad += f"{response}\nObservation: {observation}\nThought: "

    return "최대 반복 횟수 초과"
