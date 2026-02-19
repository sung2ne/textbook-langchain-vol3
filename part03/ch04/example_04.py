from pydantic import BaseModel, ValidationError
from typing import Type
import json


class RetryParser:
    """실패 시 재시도하는 파서"""

    def __init__(self, llm, max_retries=3):
        self.llm = llm
        self.max_retries = max_retries

    def parse(self, question: str, output_model: Type[BaseModel]) -> BaseModel:
        """파싱 (재시도 포함)"""

        schema = output_model.model_json_schema()
        last_error = None

        for attempt in range(self.max_retries):
            # 프롬프트 생성
            prompt = self._create_prompt(question, schema, last_error)

            # 응답 생성
            response = self.llm.invoke(prompt).strip()

            try:
                # JSON 추출 및 파싱
                data = self._extract_json(response)
                return output_model(**data)

            except (json.JSONDecodeError, ValidationError) as e:
                last_error = str(e)
                print(f"시도 {attempt + 1} 실패: {last_error}")

        raise ValueError(f"최대 재시도 후 실패: {last_error}")

    def _create_prompt(self, question: str, schema: dict, error: str = None) -> str:
        """프롬프트 생성"""
        schema_str = json.dumps(schema, indent=2, ensure_ascii=False)

        prompt = f"""질문: {question}

JSON 스키마:
{schema_str}

"""
        if error:
            prompt += f"""이전 오류: {error}
위 오류를 피해서 올바른 JSON을 생성하세요.

"""

        prompt += "JSON 출력:"
        return prompt

    def _extract_json(self, response: str) -> dict:
        """응답에서 JSON 추출"""
        if "
