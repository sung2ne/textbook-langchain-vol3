executor = AgentExecutor(
    agent=agent,
    tools=tools,

    # 출력 옵션
    verbose=True,           # 과정 출력
    return_intermediate_steps=True,  # 중간 단계 반환

    # 실행 제어
    max_iterations=10,      # 최대 반복 횟수
    max_execution_time=60,  # 최대 실행 시간 (초)
    early_stopping_method="generate",  # 조기 종료 방식

    # 오류 처리
    handle_parsing_errors=True,  # 파싱 오류 처리
)

# 중간 단계 확인
result = executor.invoke({"input": "10 + 20을 계산해줘"})

print("최종 답변:", result["output"])
print("중간 단계:", result.get("intermediate_steps", []))
