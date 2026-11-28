import logging

# 파이썬 로깅 켜기
logging.basicConfig(level=logging.DEBUG)

# LangChain 실행 과정 전체를 자세히 출력 (디버그 모드)
from langchain_core.globals import set_debug
set_debug(True)
