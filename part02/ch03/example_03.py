import csv
from langchain_core.tools import tool


@tool
def read_csv(file_path: str) -> str:
    """
    CSV 파일을 읽습니다.

    Args:
        file_path: CSV 파일 경로
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        if not rows:
            return "빈 CSV 파일입니다."

        # 컬럼 정보
        columns = list(rows[0].keys())
        result = [f"컬럼: {', '.join(columns)}"]
        result.append(f"총 {len(rows)}개 행")
        result.append("-" * 40)

        # 처음 10개 행
        for i, row in enumerate(rows[:10], 1):
            values = [str(v)[:20] for v in row.values()]
            result.append(f"{i}. {' | '.join(values)}")

        if len(rows) > 10:
            result.append(f"... 외 {len(rows) - 10}개 행")

        return "\n".join(result)

    except Exception as e:
        return f"CSV 읽기 오류: {e}"


@tool
def query_csv(file_path: str, column: str, value: str) -> str:
    """
    CSV 파일에서 조건에 맞는 행을 검색합니다.

    Args:
        file_path: CSV 파일 경로
        column: 검색할 컬럼명
        value: 검색할 값
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        if not rows:
            return "빈 CSV 파일입니다."

        if column not in rows[0]:
            return f"'{column}' 컬럼이 없습니다. 컬럼 목록: {list(rows[0].keys())}"

        # 검색
        matches = [row for row in rows if value.lower() in str(row[column]).lower()]

        if not matches:
            return f"'{column}'에서 '{value}'를 찾을 수 없습니다."

        result = [f"{len(matches)}개 결과 발견:"]
        for i, row in enumerate(matches[:10], 1):
            result.append(f"{i}. {dict(row)}")

        return "\n".join(result)

    except Exception as e:
        return f"CSV 검색 오류: {e}"


@tool
def write_csv(file_path: str, data: str) -> str:
    """
    CSV 파일을 작성합니다.

    Args:
        file_path: 저장할 파일 경로
        data: JSON 형식 데이터 (딕셔너리의 리스트, 예: [{"name": "A"}, {"name": "B"}])
    """
    import json

    try:
        rows = json.loads(data)

        if not rows or not isinstance(rows, list):
            return '유효한 데이터가 없습니다. 예: [{"name": "A"}, {"name": "B"}]'

        with open(file_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

        return f"CSV 저장 완료: {file_path} ({len(rows)}개 행)"

    except json.JSONDecodeError:
        # JSON은 큰따옴표만 쓴다. 파이썬식 작은따옴표({'key': 'value'})는 파싱 오류가 난다
        return 'JSON 파싱 오류. 올바른 형식: [{"key": "value"}, ...]'
    except Exception as e:
        return f"CSV 쓰기 오류: {e}"
