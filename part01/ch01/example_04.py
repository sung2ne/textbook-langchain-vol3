from langchain_ollama import OllamaLLM


def calculator(expression: str) -> str:
    """수학 계산을 합니다. 입력: 파이썬 수식 (예: 2 + 3)"""
    try:
        return str(eval(expression))
    except Exception:
        return "계산 오류"


llm = OllamaLLM(model="llama3.2", temperature=0)
print(run_agent("100의 제곱근은?", {"calculator": calculator}, llm, max_iterations=5))
