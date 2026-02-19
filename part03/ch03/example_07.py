import json
import os


class PersistentMemoryAgent:
    """파일에 저장되는 영속적 메모리"""

    def __init__(self, llm, memory_file="memory.json"):
        self.llm = llm
        self.memory_file = memory_file
        self.history = self._load_memory()

    def _load_memory(self) -> list:
        """파일에서 메모리 로드"""
        if os.path.exists(self.memory_file):
            with open(self.memory_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def _save_memory(self):
        """파일에 메모리 저장"""
        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)

    def chat(self, message: str) -> str:
        """대화"""
        # 최근 10개 대화 사용
        recent = self.history[-10:]
        history_text = "\n".join([
            f"{'사용자' if h['role'] == 'user' else '에이전트'}: {h['content']}"
            for h in recent
        ])

        prompt = f"""이전 대화:
{history_text}

사용자: {message}

에이전트:"""

        response = self.llm.invoke(prompt).strip()

        # 대화 기록 추가
        self.history.append({"role": "user", "content": message})
        self.history.append({"role": "assistant", "content": response})

        # 파일 저장
        self._save_memory()

        return response

    def get_history(self) -> list:
        """전체 기록 반환"""
        return self.history

    def clear_history(self):
        """기록 삭제"""
        self.history = []
        self._save_memory()


# 사용
agent = PersistentMemoryAgent(llm, "my_chat_history.json")

# 대화
print(agent.chat("안녕!"))
print(agent.chat("내 이름은 철수야"))

# 프로그램 재시작 후에도 기억 유지
# agent2 = PersistentMemoryAgent(llm, "my_chat_history.json")
# print(agent2.chat("내 이름 기억해?"))  # 철수 기억
