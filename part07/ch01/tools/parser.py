from langchain_core.tools import tool
from typing import List, Dict
import re


@tool
def parse_code(code: str, language: str) -> Dict:
    """코드를 파싱하여 구조를 분석합니다."""
    lines = code.split("\n")
    functions = []
    classes = []

    for i, line in enumerate(lines):
        stripped = line.strip()
        if language == "python":
            if stripped.startswith("def "):
                func_name = stripped[4:stripped.find("(")]
                functions.append({"name": func_name, "line": i + 1})
            elif stripped.startswith("class "):
                class_name = stripped[6:stripped.find("(") if "(" in stripped else stripped.find(":")]
                classes.append({"name": class_name, "line": i + 1})

    return {
        "total_lines": len(lines),
        "functions": functions,
        "classes": classes,
        "language": language
    }
