# 에이전틱 RAG
class AdaptiveRAG:
    """적응형 RAG"""

    def query(self, question):
        # 1. 첫 번째 검색
        results = self.search(question)

        # 2. 결과 평가
        if self.is_sufficient(results):
            return self.generate(question, results)

        # 3. 추가 검색 (에이전트적 판단)
        expanded_query = self.expand_query(question)
        results.extend(self.search(expanded_query))

        # 4. 웹 검색 (도구 사용)
        if not self.is_sufficient(results):
            web_results = self.web_search(question)
            results.extend(web_results)

        return self.generate(question, results)
