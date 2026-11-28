import sys


def check_environment():
    """환경 확인"""
    print("=== 3권 환경 확인 ===\n")

    # Python
    ok = (3, 11) <= sys.version_info[:2] <= (3, 14)
    print(f"{'✓' if ok else '✗'} Python: {sys.version.split()[0]} (3.11~3.14 필요)")

    # LangChain
    try:
        import langchain
        print(f"✓ LangChain: {langchain.__version__}")
    except ImportError:
        print("✗ LangChain 설치 필요")

    # 구형 에이전트 API (AgentExecutor 등)
    try:
        from langchain_classic.agents import AgentExecutor
        print("✓ langchain-classic: 설치됨")
    except ImportError:
        print("✗ langchain-classic 설치 필요: pip install langchain-classic==1.1.0")

    # LangGraph
    try:
        import langgraph
        print(f"✓ LangGraph: 설치됨")
    except ImportError:
        print("✗ LangGraph 설치 필요: pip install langgraph==1.2.24")

    # Ollama
    try:
        from langchain_ollama import OllamaLLM
        llm = OllamaLLM(model="llama3.2")
        response = llm.invoke("Hi")
        print(f"✓ Ollama: 연결 성공")
    except Exception as e:
        print(f"✗ Ollama: {e}")

    # 웹 검색
    try:
        from ddgs import DDGS
        print(f"✓ DuckDuckGo Search (ddgs): 설치됨")
    except ImportError:
        print("✗ DuckDuckGo: pip install ddgs==9.16.1")

    # ChromaDB
    try:
        import chromadb
        print(f"✓ ChromaDB: {chromadb.__version__}")
    except ImportError:
        print("✗ ChromaDB 설치 필요")

    print("\n=== 확인 완료 ===")


if __name__ == "__main__":
    check_environment()
