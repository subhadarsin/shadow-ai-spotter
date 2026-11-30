import streamlit as st
from src.detector import load_catalog, analyze

catalog = load_catalog()
df = analyze("data/sample_logs.csv", catalog)
shadow = df[df["approved"] == False]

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