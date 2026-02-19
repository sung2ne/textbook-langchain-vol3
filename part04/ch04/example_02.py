# 스트리밍으로 실행 과정 확인
for output in app.stream({
    "input": "파이썬 최신 버전 검색해줘",
    "agent_outcome": "",
    "intermediate_steps": [],
    "final_answer": ""
}):
    for node_name, node_output in output.items():
        print(f"[{node_name}]")
        if "agent_outcome" in node_output:
            print(f"  LLM 출력: {node_output['agent_outcome'][:100]}...")
        if "intermediate_steps" in node_output and node_output["intermediate_steps"]:
            for step in node_output["intermediate_steps"]:
                print(f"  도구: {step[0]['tool']}")
                print(f"  결과: {step[1][:50]}...")
        if "final_answer" in node_output:
            print(f"  최종: {node_output['final_answer']}")
    print("-" * 40)
