from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import tool
from langchain.prompts import PromptTemplate
import os
import json


@tool
def read_text(file_path: str) -> str:
    """텍스트 파일을 읽습니다."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        return content[:3000] if len(content) > 3000 else content
    except Exception as e:
        return f"오류: {e}"


@tool
def write_text(file_path: str, content: str) -> str:
    """텍스트 파일을 작성합니다."""
    try:
        os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"저장 완료: {file_path}"
    except Exception as e:
        return f"오류: {e}"


@tool
def list_files(dir_path: str) -> str:
    """디렉토리 파일 목록을 반환합니다."""
    try:
        items = os.listdir(dir_path)
        return "\n".join(items) if items else "빈 디렉토리"
    except Exception as e:
        return f"오류: {e}"


@tool
def file_info(file_path: str) -> str:
    """파일 정보를 반환합니다."""
    try:
        stat = os.stat(file_path)
        return f"크기: {stat.st_size} bytes\n수정일: {stat.st_mtime}"
    except Exception as e:
        return f"오류: {e}"


# 에이전트 설정
tools = [read_text, write_text, list_files, file_info]

PROMPT = """You are a file management assistant. Use the available tools to help with file operations. Respond in Korean.

Tools:
{tools}

Format:
Question: the question
Thought: your thinking
Action: tool name from [{tool_names}]
Action Input: input for the tool
Observation: tool result
... (repeat as needed)
Thought: I have the answer
Final Answer: your answer in Korean

Question: {input}
Thought: {agent_scratchpad}"""

prompt = PromptTemplate.from_template(PROMPT)

llm = OllamaLLM(model="llama4")
agent = create_react_agent(llm, tools, prompt)
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True
)

# 테스트
result = executor.invoke({"input": "현재 디렉토리의 파일 목록을 보여줘"})
print(result["output"])
