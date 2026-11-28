# LLM만 따로 테스트 (ChatOllama는 AIMessage를 돌려줌)
response = llm.invoke("간단한 질문에 답해주세요.")
print(response.content)
