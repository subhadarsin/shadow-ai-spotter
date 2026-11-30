import streamlit as st
import plotly.express as px
from src.detector import load_catalog, analyze

st.set_page_config(page_title="ShadowAI Spotter", page_icon="🛡️", layout="wide")

# ---------- Styling for the number cards ----------
st.markdown("""
<style>
.kpi {background: linear-gradient(135deg, #1f2937, #111827);
      border: 1px solid #374151; border-radius: 14px; padding: 18px 20px;}
.kpi .label {color: #9ca3af; font-size: 0.85rem; letter-spacing: 0.05em;}
.kpi .value {color: #ffffff; font-size: 2.2rem; font-weight: 700;}
</style>
""", unsafe_allow_html=True)


def kpi(column, label, value, color):
    column.markdown(
        f'<div class="kpi" style="border-left: 6px solid {color}">'
        f'<div class="label">{label}</div>'
        f'<div class="value">{value}</div></div>',
        unsafe_allow_html=True,
    )


def tidy(fig):
    """Make a chart blend into the dark page."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=40, b=10),
        legend_title_text="",
    )
    return fig


# ---------- Load data ----------
catalog = load_catalog()
df = analyze("data/sample_logs.csv", catalog)

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
departments = st.sidebar.multiselect(
    "Department",
    sorted(df["department"].unique()),
    default=sorted(df["department"].unique()),
)
min_score = st.sidebar.slider("Minimum risk score", 0, 6, 0)

df = df[df["department"].isin(departments) & (df["score"] >= min_score)]

if df.empty:
    st.warning("No events match these filters.")
    st.stop()

df = df.copy()
df["status"] = df["approved"].map({True: "Approved", False: "Shadow AI"})
shadow = df[df["approved"] == False]

# ---------- Header ----------
st.title("🛡️ ShadowAI Spotter")
st.caption("Detecting unapproved AI usage from network logs (synthetic data)")

# ---------- Number cards ----------
c1, c2, c3, c4 = st.columns(4)
kpi(c1, "AI REQUESTS", len(df), "#3b82f6")
kpi(c2, "SHADOW AI REQUESTS", len(shadow), "#ef4444")
kpi(c3, "USERS INVOLVED", shadow["user"].nunique(), "#f59e0b")
kpi(c4, "HIGHEST SCORE", int(df["score"].max()), "#a855f7")

st.write("")

# ---------- Row 1: donut + services ----------
left, right = st.columns(2)

with left:
    fig = px.pie(df, names="status", hole=0.55, title="Approved vs Shadow AI",
                 color="status",
                 color_discrete_map={"Approved": "#22c55e", "Shadow AI": "#ef4444"})
    st.plotly_chart(tidy(fig))

with right:
    services = df["service"].value_counts().reset_index()
    services.columns = ["service", "requests"]
    fig = px.bar(services, x="service", y="requests", title="Requests per AI service",
                 color="requests", color_continuous_scale="Blues")
    fig.update_coloraxes(showscale=False)
    st.plotly_chart(tidy(fig))

# ---------- Row 2: riskiest users + departments ----------
left, right = st.columns(2)

with left:
    users = df.groupby("user")["score"].sum().reset_index().sort_values("score")
    fig = px.bar(users, x="score", y="user", orientation="h",
                 title="Riskiest users (total score)",
                 color="score", color_continuous_scale="Reds")
    fig.update_coloraxes(showscale=False)
    st.plotly_chart(tidy(fig))

with right:
    depts = shadow["department"].value_counts().reset_index()
    depts.columns = ["department", "shadow requests"]
    fig = px.bar(depts, x="department", y="shadow requests",
                 title="Shadow AI by department",
                 color="department", color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(showlegend=False)
    st.plotly_chart(tidy(fig))

# ---------- Activity by hour ----------
hours = df.groupby("hour").size().reset_index(name="requests")
fig = px.area(hours, x="hour", y="requests", title="AI activity by hour of day",
              markers=True)
fig.update_traces(line_color="#38bdf8")
fig.add_vrect(x0=-0.5, x1=6.5, fillcolor="#ef4444", opacity=0.12, line_width=0)
fig.add_vrect(x0=19.5, x1=23.5, fillcolor="#ef4444", opacity=0.12, line_width=0)
st.plotly_chart(tidy(fig))
st.caption("Red zones are outside work hours (before 07:00, from 20:00) and add risk points.")

# ---------- Event table ----------
st.subheader("🚨 High-risk events")
risky = df[df["score"] >= 4][["user", "department", "service", "bytes_out", "hour", "score"]]
st.dataframe(
    risky.sort_values("score", ascending=False),
    hide_index=True,
    column_config={
        "score": st.column_config.ProgressColumn(
            "Risk score", min_value=0, max_value=6, format="%d"),
        "bytes_out": st.column_config.NumberColumn("Bytes sent", format="%d"),
    },
)