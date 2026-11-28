from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
import json


def get_json_response(llm, question: str, schema: dict) -> dict:
    """JSON 형식 응답 생성"""

    schema_str = json.dumps(schema, indent=2, ensure_ascii=False)

    prompt = f"""다음 질문에 JSON 형식으로 답하세요.

질문: {question}

출력 스키마:
{schema_str}

위 스키마에 맞게 JSON만 출력하세요 (설명 없이):"""

    response = llm.invoke(prompt).strip()

    # JSON 추출
    try:
        # ```json 블록 처리
        if "```json" in response:
            json_str = response.split("```json")[1].split("```")[0]
        elif "```" in response:
            json_str = response.split("```")[1].split("```")[0]
        else:
            json_str = response

        return json.loads(json_str.strip())

    except json.JSONDecodeError as e:
        return {"error": f"JSON 파싱 오류: {e}", "raw": response}


# 사용
llm = OllamaLLM(model="llama3.2")

schema = {
    "name": "문자열",
    "age": "숫자",
    "occupation": "문자열",
    "skills": ["문자열 배열"]
}

result = get_json_response(
    llm,
    "파이썬 개발자 철수(28세)의 정보를 알려줘. 스킬은 Python, FastAPI, Docker입니다.",
    schema
)
print(json.dumps(result, indent=2, ensure_ascii=False))
