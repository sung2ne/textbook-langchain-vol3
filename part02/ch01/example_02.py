@tool("word_counter")
def get_word_count(text: str) -> str:
    """단어 수를 세는 도구입니다."""
    return f"{len(text.split())}개"


print(get_word_count.name)  # word_counter
