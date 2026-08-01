import streamlit as st
import pandas as pd
import plotly.express as px
import google.generativeai as genai
import os
from dotenv import load_dotenv

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Life-OS Dashboard",
    page_icon="📱",
    layout="wide"
)

# -----------------------------
# Title
# -----------------------------
st.title("📱 Life-OS Dashboard")

st.caption("Analyze your daily screen time and improve your productivity with AI-powered insights.")

# -----------------------------
# Read CSV
# -----------------------------

# -----------------------------
# Gemini Configuration
# -----------------------------

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-3.5-flash")

df = pd.read_csv("screentime.csv")

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("⚙️ Controls")

selected_date = st.sidebar.selectbox(
    "Select Date",
    df["Date"].unique()
)

goal = st.sidebar.slider(
    "Daily Goal (Minutes)",
    min_value=60,
    max_value=600,
    value=240,
    step=30
)

# -----------------------------
# Filter Data
# -----------------------------
today = df[df["Date"] == selected_date]

# -----------------------------
# Show Results
# -----------------------------
# -----------------------------
# KPI Calculations
# -----------------------------

# Total screen time
total_minutes = today["Minutes_Used"].sum()

# Total apps used today
total_apps = today["App_Name"].nunique()

# Most used app
top_app = today.loc[
    today["Minutes_Used"].idxmax(),
    "App_Name"
]

# Difference from goal
difference = total_minutes - goal

# -----------------------------
# Productivity Score
# -----------------------------

if total_minutes <= goal:
    productivity_score = 100
else:
    extra_minutes = total_minutes - goal
    productivity_score = max(0, 100 - (extra_minutes // 5))

st.subheader(f"📅 Screen Time for {selected_date}")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "⏱ Total Screen Time",
    f"{total_minutes} min"
)

col2.metric(
    "📱 Top App",
    top_app
)

col3.metric(
    "🎯 Goal Status",
    f"{goal} min",
    delta=f"{difference} min",
    delta_color="inverse"
)

col4.metric(
    "⭐ Productivity Score",
    f"{productivity_score}/100"
)

col5.metric(
    "📲 Apps Used",
    total_apps
)

if productivity_score >= 80:
    st.success("🎉 Excellent! You're staying productive today.")
elif productivity_score >= 60:
    st.warning("⚠️ You're doing okay, but there's room for improvement.")
else:
    st.error("🚨 High screen time detected. Try reducing social media usage.")


with st.expander("📄 View Today's Raw Data"):
    st.dataframe(today)

st.progress(min(total_minutes / goal, 1.0))

st.write(
    f"📌 Today's Usage: **{total_minutes} minutes** | Goal: **{goal} minutes**"
)

# -----------------------------
# Charts
# -----------------------------

st.divider()

st.subheader("📊 Category-wise Screen Time")

category_data = today.groupby("Category")["Minutes_Used"].sum()

# Create two columns
col1, col2 = st.columns(2)

with col1:
    st.bar_chart(category_data)

with col2:
    fig = px.pie(
        values=category_data.values,
        names=category_data.index,
        title="Category Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)


st.divider()

st.subheader("📋 Category Summary")

summary_table = today.groupby("Category")["Minutes_Used"].sum().reset_index()

st.dataframe(summary_table, use_container_width=True)



# -----------------------------
# Daily Trend
# -----------------------------

st.divider()

st.subheader("📈 14-Day Screen Time Trend")

trend = df.groupby("Date")["Minutes_Used"].sum()

st.line_chart(trend)

# -----------------------------
# AI Productivity Coach
# -----------------------------

st.divider()

st.subheader("🤖 AI Productivity Coach")

category_summary = today.groupby("Category")["Minutes_Used"].sum()

summary_text = category_summary.to_string()

prompt = f"""
You are Life-OS, an AI wellbeing coach.

Analyze today's digital wellbeing data.

Today's screen time:

{summary_text}

Daily Goal: {goal} minutes
Actual Screen Time: {total_minutes} minutes
Productivity Score: {productivity_score}/100

Return your answer in Markdown.

Use exactly these headings:

# 📊 Screen Time Analysis

# 👍 Positive Habits

# ⚠️ Areas to Improve

# 🎯 Action Plan

Under Action Plan give 5 practical suggestions.

Suggestions should replace screen time with real activities like:

- Walking
- Gym
- Reading
- Meal prep
- Coding practice
- Meditation
- Talking with family

Don't just say "use phone less."

Be motivating and practical.
"""

st.subheader("📝 Prompt Sent to Gemini")
st.code(prompt)

try:
    response = model.generate_content(prompt)

    st.info("🤖 AI Analysis")

    if hasattr(response, "text") and response.text:
        st.markdown(response.text)
    else:
        st.write(response)

except Exception as e:
    st.error(f"Gemini Error: {e}")

st.divider()

st.subheader("🔗 Share Today's Progress")

# Store values in URL
st.query_params["date"] = selected_date
st.query_params["time"] = str(total_minutes)
st.query_params["score"] = str(productivity_score)

share_url = (
    f"http://localhost:8501/?date={selected_date}"
    f"&time={total_minutes}"
    f"&score={productivity_score}"
)

st.code(share_url)

st.info("📋 Copy this link to share today's screen time report.")

report = f"""
📱 Life-OS Daily Report

📅 Date: {selected_date}

⏱ Total Screen Time: {total_minutes} minutes

🎯 Goal: {goal} minutes

⭐ Productivity Score: {productivity_score}/100
"""

st.download_button(
    "📥 Download Report",
    report,
    file_name=f"LifeOS_{selected_date}.txt"
)

st.subheader("📄 Data Sent To AI")

st.code(summary_text)


st.divider()

st.caption("Made with ❤️ using Streamlit, Pandas and Plotly")

st.write("✅ Gemini Connected")