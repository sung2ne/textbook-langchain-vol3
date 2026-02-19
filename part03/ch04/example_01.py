from langchain_ollama import OllamaLLM
from langchain.prompts import PromptTemplate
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
        #
