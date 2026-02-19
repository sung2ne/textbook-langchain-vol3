@tool
def search_in_files(dir_path: str, search_text: str) -> str:
    """
    디렉토리 내 파일에서 텍스트를 검색합니다.

    Args:
        dir_path: 검색할 디렉토리
        search_text: 검색할 텍스트
    """
    try:
        if not os.path.isdir(dir_path):
            return f"디렉토리가 아닙니다: {dir_path}"

        results = []
        search_lower = search_text.lower()

        for root, dirs, files in os.walk(dir_path):
            for filename in files:
                # 텍스트 파일만
                if not filename.endswith((".txt", ".py", ".md", ".json", ".csv")):
                    continue

                file_path = os.path.join(root, filename)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        for i, line in enumerate(f, 1):
                            if search_lower in line.lower():
                                rel_path = os.path.relpath(file_path, dir_path)
                                results.append({
                                    "file": rel_path,
                                    "line": i,
                                    "content": line.strip()[:100]
                                })
                except:
                    continue

        if not results:
            return f"'{search_text}'를 찾을 수 없습니다."

        output = [f"{len(results)}개 결과 발견:"]
        for r in results[:20]:
            output.append(f"  {r['file']}:{r['line']}")
            output.append(f"    {r['content']}")

        if len(results) > 20:
            output.append(f"  ... 외 {len(results) - 20}개")

        return "\n".join(output)

    except Exception as e:
        return f"검색 오류: {e}"
