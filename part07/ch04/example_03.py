def generate_score_visualization(score: float) -> str:
    """점수 시각화"""

    # 점수 바 생성
    filled = int(score)
    empty = 10 - filled

    bar = "█" * filled + "░" * empty

    # 등급 결정
    if score >= 9:
        grade = "A+"
        color = "🟢"
    elif score >= 8:
        grade = "A"
        color = "🟢"
    elif score >= 7:
        grade = "B"
        color = "🟡"
    elif score >= 6:
        grade = "C"
        color = "🟠"
    else:
        grade = "D"
        color = "🔴"

    return f"""
## 전체 점수

{color} **{score:.1f}/10** ({grade})

```
{bar} {score:.1f}
```

"""


# 사용 예시
print(generate_score_visualization(8.5))
print(generate_score_visualization(5.5))
