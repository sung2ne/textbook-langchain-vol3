from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type, Optional


class WeatherInput(BaseModel):
    """날씨 조회 입력"""
    city: str = Field(description="도시 이름")
    unit: str = Field(default="celsius", description="온도 단위 (celsius/fahrenheit)")


class WeatherTool(BaseTool):
    """날씨 조회 도구"""

    name: str = "weather"
    description: str = "도시의 현재 날씨를 조회합니다."
    args_schema: Type[BaseModel] = WeatherInput

    # 추가 설정
    return_direct: bool = False  # True면 도구 결과를 바로 반환

    def _run(self, city: str, unit: str = "celsius") -> str:
        """동기 실행"""
        # 실제로는 날씨 API 호출
        temp = 20 if unit == "celsius" else 68
        symbol = "°C" if unit == "celsius" else "°F"
        return f"{city} 날씨: {temp}{symbol}, 맑음"

    async def _arun(self, city: str, unit: str = "celsius") -> str:
        """비동기 실행"""
        # 비동기 API 호출
        return self._run(city, unit)


# 사용
weather = WeatherTool()
print(weather.run({"city": "서울", "unit": "celsius"}))
