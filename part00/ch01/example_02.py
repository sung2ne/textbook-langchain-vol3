from langchain_chroma import Chroma

# 생성 (docs는 2권에서 로드·분할한 Document 목록)
vectorstore = Chroma.from_documents(
    documents=docs,
    embedding=embeddings,
    persist_directory="./chroma_db"
)

# 검색
results = vectorstore.similarity_search("질문", k=5)
