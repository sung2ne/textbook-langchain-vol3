from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.tools import tool
from typing import TypedDict, Dict, Any, List
import ast


class DocumentationState(TypedDict):
    code: str
    language: str
    documentation: Dict[str, str]


@tool
def extract_signatures(code: str) -> List[Dict[str, Any]]:
    """함수/클래스 시그니처를 추출합니다."""
    signatures = []

    try:
        tree = ast.parse(code)

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                args = []
                for arg in node.args.args:
                    annotation = ""
                    if arg.annotation:
                        annotation = ast.unparse(arg.annotation)
                    args.append({
                        "name": arg.arg,
                        "type": annotation
                    })

                return_type = ""
                if node.returns:
                    return_type = ast.unparse(node.returns)

                signatures.append({
                    "type": "function",
                    "name": node.name,
                    "args": args,
                    "return_type": return_type,
                    "has_docstring": ast.get_docstring(node) is not None,
                    "line": node.lineno
                })

            elif isinstance(node, ast.ClassDef):
                methods = []
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        methods.append(item.name)

                signatures.append({
                    "type": "class",
                    "name": node.name,
                    "methods": methods,
                    "has_docstring": ast.get_docstring(node) is not None,
                    "line": node.lineno
                })

    except SyntaxError:
        pass

    return signatures


@tool
def generate_function_doc(name: str, args: List[Dict], return_type: str, description: str = "") -> str:
    """함수 문서를 생성합니다."""
    doc_lines = ['"""']

    # 설명
    doc_lines.append(description or f"{name} 함수입니다.")
    doc_lines.append("")

    # Args
    if args:
        doc_lines.append("Args:")
        for arg in args:
            type_hint = f" ({arg['type']})" if arg.get('type') else ""
            doc_lines.append(f"    {arg['name']}{type_hint}: 설명을 추가하세요.")
        doc_lines.append("")

    # Returns
    if return_type:
        doc_lines.append("Returns:")
        doc_lines.append(f"    {return_type}: 반환값 설명을 추가하세요.")
        doc_lines.append("")

    # Example
    doc_lines.append("Example:")
    doc_lines.append(f"    >>> {name}()")
    doc_lines.append('"""')

    return "\n".join(doc_lines)


@tool
def generate_class_doc(name: str, methods: List[str], description: str = "") -> str:
    """클래스 문서를 생성합니다."""
    doc_lines = ['"""']

    # 설명
    doc_lines.append(description or f"{name} 클래스입니다.")
    doc_lines.append("")

    # Attributes
    doc_lines.append("Attributes:")
    doc_lines.append("    속성을 여기에 추가하세요.")
    doc_lines.append("")

    # Methods
    if methods:
        doc_lines.append("Methods:")
        for method in methods:
            doc_lines.append(f"    {method}: 메서드 설명")
        doc_lines.append("")

    # Example
    doc_lines.append("Example:")
    doc_lines.append(f"    >>> obj = {name}()")
    doc_lines.append('"""')

    return "\n".join(doc_lines)


class DocumenterAgent:
    """문서화 에이전트"""

    def __init__(self, model_name: str = "gpt-4o-mini"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.tools = [extract_signatures, generate_function_doc, generate_class_doc]

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """당신은 기술 문서 작성 전문가입니다.
주어진 코드에 대해 다음을 생성하세요:
1. 모듈 개요
2. 각 함수/클래스에 대한 상세 설명
3. 사용 예제
4. 주의사항

명확하고 간결한 문서를 작성하세요."""),
            ("human", "다음 코드에 대한 문서를 작성해주세요:\n\n
