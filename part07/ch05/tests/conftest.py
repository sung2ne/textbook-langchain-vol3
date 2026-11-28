import os
import pytest


@pytest.fixture(autouse=True)
def fake_openai_key(monkeypatch):
    """키가 없는 환경(CI 등)에서도 ChatOpenAI 객체를 만들 수 있게 가짜 키를 넣음"""
    if not os.getenv("OPENAI_API_KEY"):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test-not-a-real-key")
