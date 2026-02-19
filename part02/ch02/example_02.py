import requests
from langchain.tools import tool


@tool
def get_weather(city: str) -> str:
    """
    도시의 현재 날씨를 조회합니다.

    Args:
        city: 도시 이름 (예: Seoul, Tokyo, London)
    """
    # OpenWeatherMap API (API 키 필요)
    api_key = "your_api_key"
    url = f"https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",
        "lang": "kr"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        humidity = data["main"]["humidity"]

        return f"{city} 날씨: {temp}°C, {desc}, 습도 {humidity}%"

    except requests.HTTPError as e:
        if e.response.status_code == 404:
            return f"'{city}' 도시를 찾을 수 없습니다."
        return f"API 오류: {e}"
    except Exception as e:
        return f"오류: {e}"
