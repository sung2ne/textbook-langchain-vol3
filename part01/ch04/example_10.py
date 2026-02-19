# 에이전트에 연결하기 전 도구 테스트
for tool in tools:
    print(f"도구: {tool.name}")
    print(f"설명: {tool.description}")
    try:
        result = tool.run("테스트 입력")
        print(f"결과: {result[:100]}")
    except Exception as e:
        print(f"오류: {e}")
    print("-" * 40)
