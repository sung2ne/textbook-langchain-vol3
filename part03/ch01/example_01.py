from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate


def create_plan(question: str, tools: list, llm) -> list:
    """작업 계획 생성"""

    tool_descriptions = "\n".join([
        f"- {t.name}: {t.description}" for t in tools
    ])

    prompt = PromptTemplate.from_template("""다음 질문을 해결하기 위한 단계별 계획을 세우세요.

사용 가능한 도구:
{tools}

질문: {question}

계획을 다음 형식으로 작성하세요:
1. [도구명] 설명
2. [도구명] 설명
3. ...

도구가 필요 없는 단계는 [생각]으로 표시하세요.
최대 5단계 이내로 작성하세요.

계획:""")

    formatted = prompt.format(tools=tool_descriptions, question=question)
    response = llm.invoke(formatted)

    # 계획 파싱
    lines = response.strip().split("\n")
    plan = []
    for line in lines:
        line = line.strip()
        if line and line[0].isdigit():
            plan.append(line)

    return plan


# 테스트
from langchain_core.tools import tool


@tool
def search(query: str) -> str:
    """웹에서 정보를 검색합니다."""
    return f"'{query}' 검색 결과"


@tool
def calculator(expr: str) -> str:
    """수학 계산을 수행합니다."""
    try:
        return str(eval(expr))
    except Exception as e:
        return f"계산 오류: {e}"


llm = OllamaLLM(model="llama3.2")
tools = [search, calculator]

plan = create_plan("서울의 현재 인구와 면적으로 인구밀도를 계산해줘", tools, llm)
print("생성된 계획:")
for step in plan:
    print(f"  {step}")
