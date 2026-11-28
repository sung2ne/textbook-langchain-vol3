class ValidatedAgent:
    """검증기 기반 자기 수정 에이전트"""

    def __init__(self, llm, validators=None):
        self.llm = llm
        self.validators = validators or []

    def add_validator(self, name: str, validator_func):
        """검증기 추가"""
        self.validators.append({"name": name, "func": validator_func})

    def validate(self, answer: str) -> list:
        """모든 검증기 실행"""
        errors = []
        for v in self.validators:
            is_valid, message = v["func"](answer)
            if not is_valid:
                errors.append({"validator": v["name"], "message": message})
        return errors

    def generate(self, question: str) -> str:
        """답변 생성"""
        prompt = f"질문: {question}\n\n답변:"
        return self.llm.invoke(prompt).strip()

    def fix(self, question: str, answer: str, errors: list) -> str:
        """오류 수정"""
        error_text = "\n".join([f"- {e['validator']}: {e['message']}" for e in errors])

        prompt = f"""다음 오류를 수정하여 답변을 다시 작성하세요.

질문: {question}
기존 답변: {answer}

발견된 오류:
{error_text}

수정된 답변:"""

        return self.llm.invoke(prompt).strip()

    def run(self, question: str, max_iterations=3) -> dict:
        """실행"""
        answer = self.generate(question)
        print(f"📝 초안: {answer[:100]}...")

        for i in range(max_iterations):
            errors = self.validate(answer)

            if not errors:
                print(f"✅ 검증 통과 (반복 {i})")
                break

            print(f"❌ 검증 실패 ({len(errors)}개 오류)")
            for e in errors:
                print(f"   - {e['validator']}: {e['message']}")

            answer = self.fix(question, answer, errors)
            print(f"📝 수정: {answer[:100]}...")
        else:
            # 반복을 다 쓰고 끝나면 마지막으로 고친 답을 한 번 더 검증
            errors = self.validate(answer)

        return {
            "answer": answer,
            "iterations": i + 1,
            "passed_validation": len(errors) == 0
        }


# 검증기 정의
def length_validator(answer: str) -> tuple:
    """길이 검증"""
    if len(answer) < 50:
        return False, "답변이 너무 짧습니다 (최소 50자)"
    return True, ""


def korean_validator(answer: str) -> tuple:
    """한국어 검증"""
    korean_ratio = sum(1 for c in answer if ord('가') <= ord(c) <= ord('힣')) / len(answer)
    if korean_ratio < 0.3:
        return False, "한국어 비율이 낮습니다"
    return True, ""


def no_placeholder_validator(answer: str) -> tuple:
    """플레이스홀더 검증"""
    placeholders = ["[", "]", "{", "}", "TODO", "FIXME", "..."]
    for p in placeholders:
        if p in answer:
            return False, f"플레이스홀더 '{p}'가 포함되어 있습니다"
    return True, ""


# 사용
agent = ValidatedAgent(llm)
agent.add_validator("길이", length_validator)
agent.add_validator("한국어", korean_validator)
agent.add_validator("플레이스홀더", no_placeholder_validator)

result = agent.run("인공지능의 미래에 대해 설명해주세요")
print(f"\n✅ 최종:\n{result['answer']}")
