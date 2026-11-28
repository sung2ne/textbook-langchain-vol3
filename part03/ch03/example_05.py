from langchain_classic.memory import VectorStoreRetrieverMemory
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma


def create_vector_memory_agent(llm):
    """벡터 저장소 기반 메모리 에이전트"""

    # 임베딩
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    # 벡터 저장소
    vectorstore = Chroma(
        collection_name="conversation",
        embedding_function=embeddings
    )

    # 리트리버
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # 메모리
    memory = VectorStoreRetrieverMemory(retriever=retriever)

    class VectorMemoryAgent:
        def __init__(self):
            self.llm = llm
            self.memory = memory

        def chat(self, message: str) -> str:
            # 관련 대화 검색
            relevant = self.memory.load_memory_variables({"prompt": message})
            history = relevant.get("history", "")

            prompt = f"""관련 이전 대화:
{history}

사용자: {message}

에이전트:"""

            response = self.llm.invoke(prompt).strip()

            # 대화 저장
            self.memory.save_context(
                {"input": message},
                {"output": response}
            )

            return response

    return VectorMemoryAgent()


# 사용
agent = create_vector_memory_agent(llm)

# 다양한 주제로 대화
agent.chat("파이썬의 리스트 컴프리헨션에 대해 설명해줘")
agent.chat("오늘 점심 메뉴 추천해줘")
agent.chat("FastAPI 라우팅 방법 알려줘")
agent.chat("저녁은 뭘 먹을까?")

# 관련 대화 검색
print(agent.chat("파이썬 문법에 대해 더 알려줘"))  # 리스트 컴프리헨션 대화가 찾아지기를 기대
print(agent.chat("식사 관련해서 뭐라고 했지?"))  # 점심·저녁 대화가 찾아지기를 기대
