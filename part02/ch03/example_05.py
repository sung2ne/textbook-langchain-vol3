import os
from langchain_core.tools import tool


@tool
def list_directory(dir_path: str) -> str:
    """
    디렉토리의 파일 목록을 반환합니다.

    Args:
        dir_path: 디렉토리 경로
    """
    try:
        if not os.path.exists(dir_path):
            return f"경로가 존재하지 않습니다: {dir_path}"

        if not os.path.isdir(dir_path):
            return f"디렉토리가 아닙니다: {dir_path}"

        items = os.listdir(dir_path)

        if not items:
            return "빈 디렉토리입니다."

        result = [f"'{dir_path}' 내용 ({len(items)}개):"]

        # 폴더와 파일 분리
        dirs = []
        files = []

        for item in sorted(items):
            full_path = os.path.join(dir_path, item)
            if os.path.isdir(full_path):
                dirs.append(f"📁 {item}/")
            else:
                size = os.path.getsize(full_path)
                files.append(f"📄 {item} ({size:,} bytes)")

        result.extend(dirs)
        result.extend(files)

        return "\n".join(result)

    except Exception as e:
        return f"디렉토리 조회 오류: {e}"


@tool
def search_files(dir_path: str, pattern: str) -> str:
    """
    디렉토리에서 패턴과 일치하는 파일을 검색합니다.

    Args:
        dir_path: 검색할 디렉토리
        pattern: 파일명 패턴 (예: "*.txt", "*.py")
    """
    import fnmatch

    try:
        if not os.path.isdir(dir_path):
            return f"디렉토리가 아닙니다: {dir_path}"

        matches = []

        for root, dirs, files in os.walk(dir_path):
            for filename in files:
                if fnmatch.fnmatch(filename, pattern):
                    rel_path = os.path.relpath(os.path.join(root, filename), dir_path)
                    matches.append(rel_path)

        if not matches:
            return f"'{pattern}'과 일치하는 파일이 없습니다."

        result = [f"{len(matches)}개 파일 발견:"]
        for path in matches[:50]:  # 최대 50개
            result.append(f"  - {path}")

        if len(matches) > 50:
            result.append(f"  ... 외 {len(matches) - 50}개")

        return "\n".join(result)

    except Exception as e:
        return f"파일 검색 오류: {e}"
