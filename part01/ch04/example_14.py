import logging

# LangChain 로깅 활성화
logging.basicConfig(level=logging.DEBUG)
logging.getLogger("langchain").setLevel(logging.DEBUG)

# 특정 모듈만
logging.getLogger("langchain.agents").setLevel(logging.DEBUG)
logging.getLogger("langchain.tools").setLevel(logging.INFO)
