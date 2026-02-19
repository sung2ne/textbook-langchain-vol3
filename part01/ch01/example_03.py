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

        # LLM 호출
        response = llm.invoke(prompt)

        # Final Answer 확인
        if "Final Answer:" in response:
            final = response.split("Final Answer:")[-1].strip()
            return final

        # Action 파싱
        action, action_input = parse_action(response)

        if action and action in tools:
            # 도구 실행
            observation = tools[action](action_input)

            # scratchpad 업데이트
            scratchpad += f"{response}\nObservation: {observation}\nThought: "

    return "최대 반복 횟수 초과"
