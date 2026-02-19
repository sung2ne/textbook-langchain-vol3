# 도구 예시
@tool
def load_data(file_path: str) -> str:
    """데이터 파일을 로드합니다."""
    import pandas as pd
    df = pd.read_csv(file_path)
    return df.describe().to_string()


@tool
def create_chart(data_path: str, chart_type: str, x: str, y: str) -> str:
    """차트를 생성합니다."""
    import pandas as pd
    import matplotlib.pyplot as plt

    df = pd.read_csv(data_path)

    if chart_type == "bar":
        df.plot(kind="bar", x=x, y=y)
    elif chart_type == "line":
        df.plot(kind="line", x=x, y=y)

    plt.savefig("chart.png")
    return "chart.png에 저장됨"
