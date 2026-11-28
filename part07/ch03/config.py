import os
from dataclasses import dataclass


@dataclass
class Config:
    model_name: str = os.getenv("OPENAI_MODEL", "gpt-6-luna")
    auto_approve_threshold: float = 8.0
    require_human_for_security: bool = True
