# 실제 프롬프트 확인
for message in prompt.format_messages(input="테스트 질문", agent_scratchpad=[]):
    print(f"[{message.type}] {message.content}")

# 모델에 따로 넘어가는 도구 정의 확인
for t in tools:
    print(t.name, t.args)
