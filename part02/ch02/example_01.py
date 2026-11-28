import requests
from langchain_core.tools import tool


@tool
def fetch_json(url: str) -> str:
    """URL에서 JSON 데이터를 가져옵니다."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return str(data)[:1000]  # 결과 제한
    except requests.Timeout:
        return "요청 시간 초과"
    except requests.RequestException as e:
        return f"요청 오류: {e}"


# 테스트
result = fetch_json.run("https://api.github.com")
print(result)
