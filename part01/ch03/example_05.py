from langchain.chains import LLMMathChain
from langchain_ollama import OllamaLLM

llm = OllamaLLM(model="llama4")
math_chain = LLMMathChain.from_llm(llm, verbose=True)

# 자연어로 수학 문제 해결
result = math_chain.run("원의 반지름이 5일 때 넓이는?")
print(result)  # 3.14159... * 25 = 78.54...
