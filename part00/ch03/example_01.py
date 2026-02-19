# check_env.py
def check_environment():
    """환경 확인"""
    print("=== 3권 환경 확인 ===\n")

    # LangChain
    try:
        import langchain
        print(f"✓ LangChain: {langchain.__version__}")
    except ImportError:
        print("✗ LangChain 설치 필요")

    # LangGraph
    try:
        import langgraph
        print(f"✓ LangGraph: 설치됨")
    except ImportError:
        print("✗ LangGraph 설치 필요: pip install langgraph")

    # Ollama
    try:
        from langchain_ollama import OllamaLLM
        llm = OllamaLLM(model="llama4")
        response = llm.invoke("Hi")
        print(f"✓ Ollama: 연결 성공")
    except Exception as e:
        print(f"✗ Ollama: {e}")

    # 웹 검색
    try:
        from duckduckgo_search import DDGS
        print(f"✓ DuckDuckGo Search: 설치됨")
    except ImportError:
        print("✗ DuckDuckGo: pip install duckduckgo-search")

    # ChromaDB
    try:
        import chromadb
        print(f"✓ ChromaDB: {chromadb.__version__}")
    except ImportError:
        print("✗ ChromaDB 설치 필요")

    print("\n=== 확인 완료 ===")


if __name__ == "__main__":
    check_environment()
