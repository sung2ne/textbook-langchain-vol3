from IPython.display import Image, display


def visualize_workflow():
    """워크플로우 시각화"""

    graph = create_review_workflow()
    app = graph.compile()

    # Mermaid 다이어그램 생성
    mermaid = app.get_graph().draw_mermaid()
    print(mermaid)

    # PNG 이미지로 저장
    try:
        png_data = app.get_graph().draw_mermaid_png()
        with open("review_workflow.png", "wb") as f:
            f.write(png_data)
        print("워크플로우 다이어그램이 저장되었습니다.")
    except Exception as e:
        print(f"PNG 저장 실패: {e}")


# visualize_workflow()
