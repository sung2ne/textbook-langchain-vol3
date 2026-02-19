import re

def parse_action(text: str) -> tuple:
    """Action과 Action Input 파싱"""
    # Action 추출
    action_match = re.search(r"Action:\s*(.+?)(?:\n|$)", text)
    action = action_match.group(1).strip() if action_match else None

    # Action Input 추출
    input_match = re.search(r"Action Input:\s*(.+?)(?:\n|$)", text, re.DOTALL)
    action_input = input_match.group(1).strip() if input_match else None

    return action, action_input
