from langchain_core.tools import tool


@tool
def get_word_count(text: str) -> str:
    """텍스트의 단어 수를 반환합니다."""
    count = len(text.split())
    return f"{count}개 단어"


# 도구 정보 확인
print(get_word_count.name)         # get_word_count
print(get_word_count.description)  # 텍스트의 단어 수를 반환합니다.
print(get_word_count.args)         # {'text': {'title': 'Text', 'type': 'string'}}

# 직접 실행
result = get_word_count.run("Hello World Python")
print(result)  # 3개 단어
