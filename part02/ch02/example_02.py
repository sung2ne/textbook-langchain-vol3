import requests
from langchain_core.tools import tool


@tool
def get_weather(city: str) -> str:
    """
    도시의 현재 날씨를 조회합니다.

    Args:
        city: 도시 이름 (예: Seoul, Tokyo, London)
    """
    # OpenWeatherMap API (API 키 필요)
    # 도시 이름(q)으로 부르는 방식은 공식 문서에 폐기 예정(deprecated)으로 표시돼 있다.
    # 지금도 동작하지만 더 고쳐지지 않으므로, 새로 만든다면 Geocoding API로 얻은 위도·경도(lat, lon)로 부른다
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
        # e를 그대로 돌려주면 오류 메시지의 URL에 든 appid(API 키)까지 에이전트에 넘어간다
        return f"API 오류: HTTP {e.response.status_code}"
    except Exception as e:
        return f"오류: {type(e).__name__}"
