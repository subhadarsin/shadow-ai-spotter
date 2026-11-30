import csv
import yaml
import pandas as pd
import streamlit as st

# 1. Load the catalog
with open("data/ai_services.yaml") as f:
    services = yaml.safe_load(f)["services"]

# 2. The guard
def find_service(domain):
    domain = domain.lower().strip()
    for service in services:
        for listed in service["domains"]:
            if domain == listed or domain.endswith("." + listed):
                return service
    return None

# 3. The scoring function
RISK_POINTS = {"low": 1, "medium": 2, "high": 3}

def calculate_score(service, bytes_out, hour):
    if service["sanctioned"]:
        return 0
    score = RISK_POINTS[service["risk"]]
    if bytes_out > 1000000:
        score = score + 2
    if hour < 7 or hour >= 20:
        score = score + 1
    return score

# 4. Read the log and collect AI events into a list
events = []
with open("data/sample_logs.csv") as f:
    for row in csv.DictReader(f):
        service = find_service(row["domain"])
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

# 5. Turn the list into a table
df = pd.DataFrame(events)
shadow = df[df["approved"] == False]

# 6. Build the page
st.title("ShadowAI Spotter")
st.caption("Detecting unapproved AI usage from network logs (synthetic data)")

col1, col2, col3 = st.columns(3)
col1.metric("AI requests", len(df))
col2.metric("Shadow AI requests", len(shadow))
col3.metric("Users involved", shadow["user"].nunique())

st.subheader("Requests per AI service")
st.bar_chart(df["service"].value_counts())

st.subheader("Riskiest users (total score)")
st.bar_chart(df.groupby("user")["score"].sum())

st.subheader("Shadow AI by department")
st.bar_chart(shadow["department"].value_counts())

st.subheader("High-risk events (score 4 or more)")
st.dataframe(df[df["score"] >= 4])