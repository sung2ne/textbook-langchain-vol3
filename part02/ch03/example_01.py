from langchain_core.tools import tool
import os


@tool
def read_file(file_path: str) -> str:
    """
    텍스트 파일을 읽습니다.

    Args:
        file_path: 파일 경로
    """
    try:
        # 절대 경로로 바꿔 확인한다(접근 범위 제한은 아래 「보안 도구 래퍼」에서 다룬다)
        abs_path = os.path.abspath(file_path)

        if not os.path.exists(abs_path):
            return f"파일이 존재하지 않습니다: {file_path}"

        if not os.path.isfile(abs_path):
            return f"파일이 아닙니다: {file_path}"

        with open(abs_path, "r", encoding="utf-8") as f:
            content = f.read()

        # 결과 크기 제한
        if len(content) > 5000:
            return f"파일 내용 (처음 5000자):\n{content[:5000]}...\n\n[총 {len(content)}자]"

        return content

    except UnicodeDecodeError:
        return "텍스트 파일이 아니거나 인코딩 오류입니다."
    except Exception as e:
        return f"파일 읽기 오류: {e}"


# 테스트
result = read_file.run("example.txt")
print(result)
