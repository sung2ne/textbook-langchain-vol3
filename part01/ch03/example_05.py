from langchain_classic.chains import LLMMathChain
from langchain_ollama import OllamaLLM

llm = OllamaLLM(model="llama3.2", temperature=0)
math_chain = LLMMathChain.from_llm(llm, verbose=True)

# 자연어로 수학 문제 해결
result = math_chain.invoke({"question": "원의 반지름이 5일 때 넓이는?"})
print(result["answer"])  # 예: Answer:  78.53981633974483
