@tool
def write_file(file_path: str, content: str) -> str:
    """
    텍스트 파일을 작성합니다.

    Args:
        file_path: 파일 경로
        content: 작성할 내용
    """
    try:
        # 디렉토리 생성
        dir_path = os.path.dirname(file_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        return f"파일 저장 완료: {file_path} ({len(content)}자)"

    except Exception as e:
        return f"파일 쓰기 오류: {e}"


# 사용
result = write_file.run({
    "file_path": "output/test.txt",
    "content": "Hello, World!"
})
print(result)
