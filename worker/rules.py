def shell_in_container(event):
    if (
        event.type == "process_start"
        and event.details.get("process") in ("bash", "sh")
        and event.details.get("in_container")
    ):
        return {"rule_name": "shell_in_container", "severity": "high"}
    return None

def suspicious_port(event):
    if (
        event.type == "network_connect"
        and event.details.get("port") == 4444
    ):
        return {"rule_name": "suspicious_port", "severity": "medium"}
    return None

def sensitive_file(event):
    if (
        event.type == "file_write"
        and event.details.get("path", "").startswith("/etc/")
    ):
        return {"rule_name": "sensitive_file", "severity": "high"}
    return None

RULES = [shell_in_container, suspicious_port, sensitive_file]

def evaluate(event):
    alerts = []
    for rule in RULES:
        result = rule(event)
        if result is not None:
            alerts.append(result)
    return alerts