import os
import requests
from langchain_core.tools import tool
from pydantic import BaseModel, Field


class TranslateInput(BaseModel):
    text: str = Field(description="번역할 텍스트")
    target_lang: str = Field(default="ko", description="대상 언어 코드")


@tool(args_schema=TranslateInput)
def translate(text: str, target_lang: str = "ko") -> str:
    """텍스트를 번역합니다."""
    # 예시 API (실제로는 Google/DeepL 등 사용)
    url = "https://api.example.com/translate"

    payload = {
        "text": text,
        "target": target_lang
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {os.getenv('TRANSLATE_API_KEY')}"
    }

    try:
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=10
        )
        response.raise_for_status()

        result = response.json()
        return result.get("translated", "번역 실패")

    except Exception as e:
        return f"번역 오류: {e}"
