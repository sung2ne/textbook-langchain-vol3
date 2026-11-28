from langchain_core.tools import tool
import requests


@tool
def fetch_json(url: str) -> str:
    """
    URL에서 JSON 데이터를 가져옵니다.
    예: 'https://api.example.com/data'
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()
        # 결과 요약
        if isinstance(data, list):
            return f"배열 데이터, {len(data)}개 항목"
        elif isinstance(data, dict):
            keys = list(data.keys())[:5]
            return f"객체 데이터, 키: {keys}"
        else:
            return str(data)[:500]

    except Exception as e:
        return f"요청 오류: {e}"
