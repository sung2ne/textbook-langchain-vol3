from langchain_classic.chains import RetrievalQA
from langchain_ollama import OllamaLLM

qa_chain = RetrievalQA.from_chain_type(
    llm=OllamaLLM(model="llama3.2"),
    retriever=vectorstore.as_retriever(),
    return_source_documents=True
)

result = qa_chain.invoke({"query": "질문"})
