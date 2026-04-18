"""
app.py  ─  Poll Results Visualizer  ─  Streamlit Dashboard
Run with:  streamlit run app.py
"""

import os, sys, io, base64
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from generate_data import generate_poll_data
from preprocess   import load_and_clean
from analysis     import (vote_share, avg_satisfaction_by,
                           trend_over_time, cross_tab, summary_stats)

# ─────────────────────────────────────────────────────────────────────────────
#  Page config
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Poll Results Visualizer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
#  Custom CSS  ── dark, editorial, professional
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0d0f14;
    color: #e8e8e8;
}
h1, h2, h3, h4 {
    font-family: 'Syne', sans-serif !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #111318 !important;
    border-right: 1px solid #1e2230;
}
section[data-testid="stSidebar"] * { color: #cdd1db !important; }

/* Metric cards */
[data-testid="stMetric"] {
    background: #161922;
    border: 1px solid #1e2230;
    border-radius: 12px;
    padding: 14px 18px;
}
[data-testid="stMetricLabel"]  { font-size: 0.72rem !important; color: #7a8299 !important; }
[data-testid="stMetricValue"]  { font-size: 1.6rem !important; font-family: 'Syne', sans-serif !important; color: #f0f4ff !important; }
[data-testid="stMetricDelta"]  { font-size: 0.78rem !important; }

/* Tab headers */
.stTabs [data-baseweb="tab"] {
    font-family: 'Syne', sans-serif;
    font-weight: 600;
    font-size: 0.85rem;
    color: #7a8299;
    padding: 8px 20px;
    border-radius: 8px 8px 0 0;
}
.stTabs [aria-selected="true"] {
    color: #4fc3f7 !important;
    border-bottom: 2px solid #4fc3f7 !important;
}

/* Plotly chart bg */
.js-plotly-plot .plotly { background: transparent !important; }

/* Divider accent */
.section-header {
    display: flex; align-items: center; gap: 12px;
    margin: 28px 0 16px;
}
.section-header h3 { margin: 0; font-size: 1.05rem; color: #d0d8f0; }
.section-accent { flex: 1; height: 1px; background: linear-gradient(90deg, #4fc3f7 0%, transparent 100%); }

/* Upload zone */
.uploadedFile { border: 1px dashed #2e3548 !important; background: #161922 !important; }

/* DataFrame */
[data-testid="stDataFrame"] { background: #161922 !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-thumb { background: #2e3548; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
#  Helper: plotly dark theme defaults
# ─────────────────────────────────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="#161922",
    plot_bgcolor="#161922",
    font=dict(family="DM Sans", color="#cdd1db", size=12),
    margin=dict(l=20, r=20, t=40, b=20),
    legend=dict(bgcolor="#1e2230", bordercolor="#2e3548", borderwidth=1),
)
PALETTE = px.colors.qualitative.Vivid

def styled(fig):
    fig.update_layout(**PLOTLY_LAYOUT)
    fig.update_xaxes(gridcolor="#1e2230", zerolinecolor="#1e2230")
    fig.update_yaxes(gridcolor="#1e2230", zerolinecolor="#1e2230")
    return fig

def section(label: str):
    st.markdown(
        f'<div class="section-header"><h3>{label}</h3><div class="section-accent"></div></div>',
        unsafe_allow_html=True
    )

# ─────────────────────────────────────────────────────────────────────────────
#  Data loading
# ─────────────────────────────────────────────────────────────────────────────
DATA_RAW  = "data/poll_data.csv"
DATA_CLEAN = "data/cleaned_poll_data.csv"

@st.cache_data(show_spinner=False)
def get_data(uploaded=None) -> pd.DataFrame:
    if uploaded is not None:
        raw = pd.read_csv(uploaded)
        raw.to_csv(DATA_RAW, index=False)
    else:
        if not os.path.exists(DATA_RAW):
            os.makedirs("data", exist_ok=True)
            generate_poll_data().to_csv(DATA_RAW, index=False)
    return load_and_clean(DATA_RAW)

# ─────────────────────────────────────────────────────────────────────────────
#  Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Poll Results\n### Visualizer")
    st.markdown("---")

    uploaded = st.file_uploader("Upload your poll CSV", type=["csv"],
                                 help="Optional – leave empty to use the built-in synthetic dataset")

    df_full = get_data(uploaded)

    st.markdown("### 🎛️ Filters")

    regions = ["All"] + sorted(df_full["Region"].dropna().unique().tolist())
    sel_region = st.selectbox("Region", regions)

    ages = ["All"] + sorted(df_full["Age_Group"].dropna().unique().tolist())
    sel_age = st.selectbox("Age Group", ages)

    genders = ["All"] + sorted(df_full["Gender"].dropna().unique().tolist())
    sel_gender = st.selectbox("Gender", genders)

    sat_range = st.slider("Satisfaction Range", 1, 5, (1, 5))

    tools_all = sorted(df_full["Preferred_Tool"].dropna().unique().tolist())
    sel_tools = st.multiselect("Preferred Tools", tools_all, default=tools_all)

    st.markdown("---")
    if st.button("🔄 Regenerate Synthetic Data", use_container_width=True):
        st.cache_data.clear()
        os.remove(DATA_RAW) if os.path.exists(DATA_RAW) else None
        st.rerun()

    st.markdown(
        "<small style='color:#4a5270'>Built for placement & internship portfolios</small>",
        unsafe_allow_html=True
    )

# ─────────────────────────────────────────────────────────────────────────────
#  Apply filters
# ─────────────────────────────────────────────────────────────────────────────
df = df_full.copy()
if sel_region  != "All": df = df[df["Region"]    == sel_region]
if sel_age     != "All": df = df[df["Age_Group"] == sel_age]
if sel_gender  != "All": df = df[df["Gender"]    == sel_gender]
df = df[df["Satisfaction"].between(*sat_range)]
if sel_tools:            df = df[df["Preferred_Tool"].isin(sel_tools)]

if df.empty:
    st.warning("⚠️ No data matches the current filters. Please adjust the sidebar selections.")
    st.stop()

# ─────────────────────────────────────────────────────────────────────────────
#  Header
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    "<h1 style='font-family:Syne;font-size:2rem;margin-bottom:0'>📊 Poll Results Visualizer</h1>"
    "<p style='color:#7a8299;margin-top:4px'>Interactive survey analytics dashboard</p>",
    unsafe_allow_html=True
)

# ─────────────────────────────────────────────────────────────────────────────
#  KPI Cards
# ─────────────────────────────────────────────────────────────────────────────
stats = summary_stats(df)
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Responses",    f"{stats['total_responses']:,}")
c2.metric("Avg Satisfaction",   f"⭐ {stats['avg_satisfaction']}")
c3.metric("Top Tool",           stats['top_tool'])
c4.metric("Top Region",         stats['top_region'])
c5.metric("Would Recommend",    f"{stats['recommend_pct']}%")
c6.metric("Most Active Day",    stats['most_active_day'])

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
#  Tabs
# ─────────────────────────────────────────────────────────────────────────────
tabs = st.tabs(["🗳️ Vote Analysis", "😊 Satisfaction", "📈 Trends",
                "🗺️ Demographics", "💬 Feedback", "📋 Raw Data"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 – VOTE ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
with tabs[0]:
    section("Tool Preference — Vote Share")
    tool_vs = vote_share(df, "Preferred_Tool")

    col1, col2 = st.columns([3, 2])
    with col1:
        fig = px.bar(
            tool_vs, x="Preferred_Tool", y="Count",
            color="Preferred_Tool", color_discrete_sequence=PALETTE,
            text="Percentage", labels={"Preferred_Tool": "Tool", "Count": "Votes"},
            title="Votes per Tool"
        )
        fig.update_traces(texttemplate="%{text}%", textposition="outside")
        st.plotly_chart(styled(fig), use_container_width=True)

    with col2:
        fig2 = px.pie(
            tool_vs, names="Preferred_Tool", values="Count",
            color_discrete_sequence=PALETTE, hole=0.45,
            title="Vote Share %"
        )
        fig2.update_traces(textinfo="percent+label")
        st.plotly_chart(styled(fig2), use_container_width=True)

    section("Platform Preference")
    plat_vs = vote_share(df, "Fav_Platform")
    fig3 = px.bar(
        plat_vs, x="Fav_Platform", y="Percentage",
        color="Fav_Platform", color_discrete_sequence=PALETTE,
        title="Favourite Social Platform",
        labels={"Fav_Platform": "Platform", "Percentage": "Share (%)"}
    )
    fig3.update_traces(texttemplate="%{y:.1f}%", textposition="outside")
    st.plotly_chart(styled(fig3), use_container_width=True)

    section("Would Recommend?")
    rec_vs = vote_share(df, "Would_Recommend")
    fig4 = px.pie(
        rec_vs, names="Would_Recommend", values="Count",
        color_discrete_sequence=["#4fc3f7", "#f06292", "#aed581"],
        hole=0.4, title="Recommendation Split"
    )
    st.plotly_chart(styled(fig4), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 – SATISFACTION
# ══════════════════════════════════════════════════════════════════════════════
with tabs[1]:
    section("Satisfaction Distribution")
    col1, col2 = st.columns(2)

    with col1:
        hist_fig = px.histogram(
            df, x="Satisfaction", nbins=5,
            color_discrete_sequence=["#4fc3f7"],
            title="Rating Distribution",
            labels={"Satisfaction": "Rating (1–5)", "count": "Responses"}
        )
        hist_fig.update_xaxes(tickvals=[1,2,3,4,5])
        st.plotly_chart(styled(hist_fig), use_container_width=True)

    with col2:
        box_fig = px.box(
            df, x="Preferred_Tool", y="Satisfaction",
            color="Preferred_Tool", color_discrete_sequence=PALETTE,
            title="Satisfaction by Tool",
            labels={"Preferred_Tool": "Tool"}
        )
        st.plotly_chart(styled(box_fig), use_container_width=True)

    section("Average Satisfaction by Group")
    grp_col = st.selectbox("Group by", ["Age_Group", "Region", "Gender",
                                         "Education", "Employment"], key="sat_grp")
    sat_df = avg_satisfaction_by(df, grp_col)
    fig5 = px.bar(
        sat_df, x=grp_col, y="Avg_Satisfaction", error_y="Std_Dev",
        color="Avg_Satisfaction",
        color_continuous_scale="Blues",
        text="Avg_Satisfaction",
        title=f"Avg Satisfaction by {grp_col.replace('_', ' ')}",
        labels={"Avg_Satisfaction": "Avg Rating"}
    )
    fig5.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    st.plotly_chart(styled(fig5), use_container_width=True)

    section("Satisfaction vs Feedback Length")
    scatter_fig = px.scatter(
        df, x="Feedback_Length", y="Satisfaction",
        color="Preferred_Tool", size_max=8,
        color_discrete_sequence=PALETTE,
        title="Does Longer Feedback Correlate with Satisfaction?",
        labels={"Feedback_Length": "Feedback Length (chars)", "Satisfaction": "Rating"}
    )
    st.plotly_chart(styled(scatter_fig), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 – TRENDS OVER TIME
# ══════════════════════════════════════════════════════════════════════════════
with tabs[2]:
    section("Response Volume Over Time")
    freq_map = {"Monthly": "ME", "Weekly": "W", "Daily": "D"}
    freq_sel  = st.radio("Frequency", list(freq_map.keys()), horizontal=True, key="freq")
    trend_df  = trend_over_time(df, freq_map[freq_sel])

    line_fig = px.line(
        trend_df, x="Period", y="Responses",
        markers=True, color_discrete_sequence=["#4fc3f7"],
        title=f"{freq_sel} Submission Trend"
    )
    line_fig.update_traces(line_width=2.5, marker_size=7)
    st.plotly_chart(styled(line_fig), use_container_width=True)

    section("Submissions by Day of Week")
    dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    dow_df = df["Day_of_Week"].value_counts().reindex(dow_order).reset_index()
    dow_df.columns = ["Day", "Count"]
    dow_fig = px.bar(
        dow_df, x="Day", y="Count",
        color="Count", color_continuous_scale="Blues",
        title="Which Day Gets Most Responses?",
        labels={"Count": "Responses"}
    )
    st.plotly_chart(styled(dow_fig), use_container_width=True)

    section("Submission Hour Heatmap")
    df_hour = df.groupby(["Day_of_Week", "Hour"]).size().reset_index(name="Count")
    pivot = df_hour.pivot(index="Day_of_Week", columns="Hour", values="Count").fillna(0)
    pivot = pivot.reindex([d for d in dow_order if d in pivot.index])

    heat_fig = px.imshow(
        pivot, color_continuous_scale="Blues",
        title="Response Heatmap (Day × Hour)",
        labels=dict(x="Hour of Day", y="Day", color="Responses"),
        aspect="auto"
    )
    st.plotly_chart(styled(heat_fig), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 – DEMOGRAPHICS
# ══════════════════════════════════════════════════════════════════════════════
with tabs[3]:
    section("Regional Breakdown")
    reg_vs   = vote_share(df, "Region")
    map_col1, map_col2 = st.columns(2)

    with map_col1:
        fig_r = px.bar(
            reg_vs, x="Region", y="Count",
            color="Region", color_discrete_sequence=PALETTE,
            title="Responses by Region"
        )
        st.plotly_chart(styled(fig_r), use_container_width=True)

    with map_col2:
        fig_r2 = px.pie(
            reg_vs, names="Region", values="Count",
            color_discrete_sequence=PALETTE, hole=0.35,
            title="Regional Share"
        )
        st.plotly_chart(styled(fig_r2), use_container_width=True)

    section("Cross-Tab Analysis")
    row_col = st.selectbox("Row variable",   ["Age_Group","Gender","Region","Education"], key="ct_row")
    val_col = st.selectbox("Column variable",["Preferred_Tool","Fav_Platform","Would_Recommend"], key="ct_col")

    ct = cross_tab(df, row_col, val_col)
    ct_pct = ct.div(ct.sum(axis=1), axis=0).round(3) * 100

    heat2 = px.imshow(
        ct_pct, color_continuous_scale="Blues",
        title=f"{row_col.replace('_',' ')} vs {val_col.replace('_',' ')} (% share)",
        labels=dict(color="% Share"), aspect="auto", text_auto=".1f"
    )
    st.plotly_chart(styled(heat2), use_container_width=True)

    section("Stacked Bar – Tool by Age Group")
    stacked = df.groupby(["Age_Group","Preferred_Tool"]).size().reset_index(name="Count")
    stk_fig = px.bar(
        stacked, x="Age_Group", y="Count", color="Preferred_Tool",
        barmode="stack", color_discrete_sequence=PALETTE,
        title="Tool Preference by Age Group",
        labels={"Age_Group": "Age Group", "Count": "Responses"}
    )
    st.plotly_chart(styled(stk_fig), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 – FEEDBACK / WORD CLOUD
# ══════════════════════════════════════════════════════════════════════════════
with tabs[4]:
    section("Feedback Word Cloud")

    filter_sat_wc = st.select_slider(
        "Show feedback from satisfaction ≥", options=[1,2,3,4,5], value=1
    )

    wc_df  = df[df["Satisfaction"] >= filter_sat_wc]
    text   = " ".join(wc_df["Feedback"].dropna().astype(str).tolist())

    if text.strip():
        wc = WordCloud(
            width=900, height=400,
            background_color="#161922",
            colormap="Blues",
            max_words=80,
            collocations=False
        ).generate(text)

        fig_wc, ax = plt.subplots(figsize=(10, 4))
        fig_wc.patch.set_facecolor("#161922")
        ax.imshow(wc, interpolation="bilinear")
        ax.axis("off")
        st.pyplot(fig_wc)
    else:
        st.info("No feedback text to display for the selected filters.")

    section("Top Feedback Phrases")
    from collections import Counter
    import re

    stopwords = {"the","and","is","in","it","to","a","of","for","this","i",
                 "with","be","my","that","was","are","very","no","so","at","or"}
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())
    filtered = [w for w in words if w not in stopwords]
    top20 = Counter(filtered).most_common(20)

    if top20:
        tw_df = pd.DataFrame(top20, columns=["Word", "Frequency"])
        tw_fig = px.bar(
            tw_df, x="Frequency", y="Word",
            orientation="h", color="Frequency",
            color_continuous_scale="Blues",
            title="Top 20 Words in Feedback"
        )
        tw_fig.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(styled(tw_fig), use_container_width=True)

    section("Feedback Sample")
    n_samples = st.slider("Number of feedback entries to show", 5, 30, 10)
    st.dataframe(
        df[["Respondent_ID","Age_Group","Region","Satisfaction","Feedback"]]
          .dropna()
          .sample(min(n_samples, len(df)))
          .reset_index(drop=True),
        use_container_width=True
    )

# ══════════════════════════════════════════════════════════════════════════════
# TAB 6 – RAW DATA
# ══════════════════════════════════════════════════════════════════════════════
with tabs[5]:
    section("Filtered Dataset Preview")
    st.info(f"Showing {len(df):,} rows with current filters applied.")

    st.dataframe(df.head(200).reset_index(drop=True), use_container_width=True)

    section("Summary Statistics")
    st.dataframe(df.describe().round(2), use_container_width=True)

    section("Download")
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Filtered CSV",
        data=csv,
        file_name="filtered_poll_data.csv",
        mime="text/csv",
        use_container_width=True
    )
