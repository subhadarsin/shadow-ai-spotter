import csv
import yaml
import pandas as pd

RISK_POINTS = {"low": 1, "medium": 2, "high": 3}
BIG_UPLOAD = 1_000_000   # bytes (about 1 MB)

COLUMNS = ["user", "department", "domain", "service",
           "approved", "bytes_out", "hour", "score"]


def load_catalog(path="data/ai_services.yaml"):
    """Read the list of AI services from the YAML file."""
    with open(path) as f:
        return yaml.safe_load(f)["services"]


def find_service(domain, catalog):
    """Return the AI service that a domain belongs to, or None."""
    domain = domain.lower().strip()
    for service in catalog:
        for listed in service["domains"]:
            if domain == listed or domain.endswith("." + listed):
                return service
    return None


def calculate_score(service, bytes_out, hour):
    """Give an event a risk score. Approved services score 0."""
    if service["sanctioned"]:
        return 0
    score = RISK_POINTS[service["risk"]]
    if bytes_out > BIG_UPLOAD:
        score = score + 2
    if hour < 7 or hour >= 20:
        score = score + 1
    return score


def analyze(log_path, catalog):
    """Read a log file and return a table of AI events."""
    events = []
    with open(log_path) as f:
        for row in csv.DictReader(f):
            service = find_service(row["domain"], catalog)
            if service:
                hour = int(row["timestamp"][11:13])
                bytes_out = int(row["bytes_out"])
                events.append({
                    "user": row["user"],
                    "department": row["department"],
                    "domain": row["domain"],
                    "service": service["name"],
                    "approved": service["sanctioned"],
                    "bytes_out": bytes_out,
                    "hour": hour,
                    "score": calculate_score(service, bytes_out, hour),
                })
    return pd.DataFrame(events, columns=COLUMNS)