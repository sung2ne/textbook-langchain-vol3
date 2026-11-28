import os
import json
from langchain_core.tools import tool


@tool
def read_json(file_path: str) -> str:
    """
    JSON 파일을 읽습니다.

    Args:
        file_path: JSON 파일 경로
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 포맷팅
        formatted = json.dumps(data, ensure_ascii=False, indent=2)

        if len(formatted) > 3000:
            return f"JSON 내용 (처음 3000자):\n{formatted[:3000]}...\n\n[총 {len(formatted)}자]"

        return formatted

    except json.JSONDecodeError as e:
        return f"JSON 파싱 오류: {e}"
    except Exception as e:
        return f"파일 읽기 오류: {e}"


@tool
def write_json(file_path: str, data: str) -> str:
    """
    JSON 파일을 작성합니다.

    Args:
        file_path: 저장할 파일 경로
        data: JSON 문자열
    """
    try:
        parsed = json.loads(data)

        dir_path = os.path.dirname(file_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(parsed, f, ensure_ascii=False, indent=2)

        return f"JSON 저장 완료: {file_path}"

    except json.JSONDecodeError as e:
        return f"JSON 파싱 오류: {e}"
    except Exception as e:
        return f"파일 쓰기 오류: {e}"


@tool
def query_json(file_path: str, path: str) -> str:
    """
    JSON 파일에서 특정 경로의 값을 조회합니다.

    Args:
        file_path: JSON 파일 경로
        path: 조회 경로 (예: "users.0.name", "config.database.host")
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 경로 탐색
        keys = path.split(".")
        current = data

        for key in keys:
            if isinstance(current, dict):
                if key not in current:
                    return f"'{key}'를 찾을 수 없습니다."
                current = current[key]
            elif isinstance(current, list):
                try:
                    index = int(key)
                    current = current[index]
                except (ValueError, IndexError):
                    return f"리스트 인덱스 오류: {key}"
            else:
                return f"'{key}'에서 더 이상 탐색할 수 없습니다."

        return json.dumps(current, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"JSON 조회 오류: {e}"
