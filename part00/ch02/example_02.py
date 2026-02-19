# 고정된 순서
chain = prompt | llm | output_parser
result = chain.invoke({"input": "질문"})
