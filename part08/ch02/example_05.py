from abc import ABC, abstractmethod
from typing import List, Dict
import requests


class AlertChannel(ABC):
    """알림 채널 추상 클래스"""

    @abstractmethod
    def send(self, title: str, message: str, severity: str):
        """알림 전송"""
        pass


class SlackAlert(AlertChannel):
    """Slack 알림"""

    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url

    def send(self, title: str, message: str, severity: str):
        """Slack으로 알림 전송"""

        color = {
            "info": "#36a64f",
            "warning": "#ffcc00",
            "error": "#ff0000",
            "critical": "#8b0000"
        }.get(severity, "#808080")

        payload = {
            "attachments": [{
                "color": color,
                "title": title,
                "text": message,
                "fields": [
                    {"title": "Severity", "value": severity, "short": True},
                    {"title": "Time", "value": datetime.now().isoformat(), "short": True}
                ]
            }]
        }

        try:
            requests.post(self.webhook_url, json=payload, timeout=5)
        except Exception as e:
            print(f"Slack 알림 실패: {e}")


class EmailAlert(AlertChannel):
    """이메일 알림"""

    def __init__(self, smtp_config: Dict):
        self.config = smtp_config

    def send(self, title: str, message: str, severity: str):
        """이메일로 알림 전송"""
        import smtplib
        from email.mime.text import MIMEText

        msg = MIMEText(f"{message}\n\nSeverity: {severity}")
        msg["Subject"] = f"[{severity.upper()}] {title}"
        msg["From"] = self.config["from"]
        msg["To"] = self.config["to"]

        try:
            with smtplib.SMTP(self.config["host"], self.config["port"]) as server:
                server.starttls()
                server.login(self.config["user"], self.config["password"])
                server.send_message(msg)
        except Exception as e:
            print(f"이메일 알림 실패: {e}")


class AlertManager:
    """알림 관리자"""

    def __init__(self):
        self.channels: List[AlertChannel] = []
        self.rules: List[Dict] = []

    def add_channel(self, channel: AlertChannel):
        """채널 추가"""
        self.channels.append(channel)

    def add_rule(self, condition: callable, severity: str):
        """알림 규칙 추가"""
        self.rules.append({"condition": condition, "severity": severity})

    def check_and_alert(self, metrics: Dict, title: str):
        """메트릭 확인 및 알림"""

        for rule in self.rules:
            if rule["condition"](metrics):
                self.send_alert(
                    title,
                    f"Metrics: {json.dumps(metrics, indent=2)}",
                    rule["severity"]
                )

    def send_alert(self, title: str, message: str, severity: str):
        """모든 채널로 알림 전송"""

        for channel in self.channels:
            try:
                channel.send(title, message, severity)
            except Exception as e:
                print(f"알림 전송 실패: {e}")


# 사용 예시
alert_manager = AlertManager()

# Slack 채널 추가
# alert_manager.add_channel(SlackAlert("https://hooks.slack.com/..."))

# 알림 규칙 추가
alert_manager.add_rule(
    lambda m: m.get("error_rate", 0) > 0.1,
    "error"
)
alert_manager.add_rule(
    lambda m: m.get("latency_p99", 0) > 5000,
    "warning"
)

# 메트릭 확인
# alert_manager.check_and_alert(
#     {"error_rate": 0.15, "latency_p99": 3000},
#     "Code Review Agent Alert"
# )
