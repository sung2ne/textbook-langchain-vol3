class TimingCallbackHandler(BaseCallbackHandler):
    """실행 시간 측정 콜백"""

    def __init__(self):
        self.timings = {}
        self.current_start = None

    def on_llm_start(self, *args, **kwargs):
        self.current_start = time.time()

    def on_llm_end(self, *args, **kwargs):
        elapsed = time.time() - self.current_start
        self.timings.setdefault("llm", []).append(elapsed)

    def on_tool_start(self, *args, **kwargs):
        self.current_start = time.time()

    def on_tool_end(self, *args, **kwargs):
        elapsed = time.time() - self.current_start
        self.timings.setdefault("tool", []).append(elapsed)

    def get_report(self):
        report = []
        for key, times in self.timings.items():
            report.append(f"{key}: 총 {sum(times):.2f}초, 평균 {sum(times)/len(times):.2f}초")
        return "\n".join(report)


timing = TimingCallbackHandler()
executor = AgentExecutor(agent=agent, tools=tools)

result = executor.invoke({"input": "테스트"}, config={"callbacks": [timing]})
print(timing.get_report())
