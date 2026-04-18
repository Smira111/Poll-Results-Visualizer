"""
main.py  – CLI entry point for the Poll Results Visualizer project.
Generates data, cleans it, runs summary analytics, and saves outputs.
Run:  python main.py
For the dashboard run:  streamlit run app.py
"""

import os, sys
sys.path.insert(0, "src")

from generate_data import generate_poll_data
from preprocess    import load_and_clean
from analysis      import (vote_share, avg_satisfaction_by,
                            trend_over_time, summary_stats)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

os.makedirs("data",    exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("images",  exist_ok=True)

print("=" * 60)
print("   POLL RESULTS VISUALIZER  ─  Pipeline Runner")
print("=" * 60)

# ── 1. Generate data ──────────────────────────────────────────
print("\n[1/5] Generating synthetic poll dataset …")
raw = generate_poll_data(n=500)
raw.to_csv("data/poll_data.csv", index=False)
print(f"      Raw rows: {len(raw)}")

# ── 2. Clean data ─────────────────────────────────────────────
print("\n[2/5] Cleaning & preprocessing …")
df = load_and_clean("data/poll_data.csv")
df.to_csv("data/cleaned_poll_data.csv", index=False)

# ── 3. Analytics ──────────────────────────────────────────────
print("\n[3/5] Running analytics …")
stats = summary_stats(df)
print("  Summary:", stats)

tool_vs = vote_share(df, "Preferred_Tool")
tool_vs.to_csv("outputs/tool_vote_share.csv", index=False)

sat_by_age = avg_satisfaction_by(df, "Age_Group")
sat_by_age.to_csv("outputs/satisfaction_by_age.csv", index=False)

trend = trend_over_time(df, "ME")
trend.to_csv("outputs/monthly_trend.csv", index=False)

# ── 4. Static charts ─────────────────────────────────────────
print("\n[4/5] Generating static charts …")

sns.set_style("darkgrid")
plt.rcParams.update({"figure.dpi": 120, "axes.facecolor": "#0d0f14",
                     "figure.facecolor": "#0d0f14", "axes.labelcolor": "white",
                     "xtick.color": "white", "ytick.color": "white",
                     "text.color": "white"})

# Bar chart
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(tool_vs["Preferred_Tool"], tool_vs["Count"],
       color=sns.color_palette("tab10", len(tool_vs)))
ax.set_title("Tool Preference – Vote Count", fontsize=14, pad=12)
ax.set_xlabel("Tool"); ax.set_ylabel("Votes")
plt.tight_layout()
plt.savefig("images/bar_tool_preference.png")
plt.close()

# Pie chart
fig, ax = plt.subplots(figsize=(6, 6))
ax.pie(tool_vs["Count"], labels=tool_vs["Preferred_Tool"],
       autopct="%1.1f%%", startangle=140,
       colors=sns.color_palette("tab10", len(tool_vs)))
ax.set_title("Vote Share by Tool")
plt.tight_layout()
plt.savefig("images/pie_vote_share.png")
plt.close()

# Satisfaction histogram
fig, ax = plt.subplots(figsize=(7, 4))
sns.histplot(df["Satisfaction"], bins=5, kde=True, color="#4fc3f7", ax=ax)
ax.set_title("Satisfaction Distribution")
plt.tight_layout()
plt.savefig("images/hist_satisfaction.png")
plt.close()

# Monthly trend
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(trend["Period"].astype(str), trend["Responses"],
        marker="o", color="#4fc3f7", linewidth=2.5)
ax.set_title("Monthly Response Volume")
ax.tick_params(axis="x", rotation=45)
plt.tight_layout()
plt.savefig("images/line_monthly_trend.png")
plt.close()

print("      Charts saved to images/")

# ── 5. Done ───────────────────────────────────────────────────
print("\n[5/5] Pipeline complete!")
print("\n  Outputs:")
for f in os.listdir("outputs"):
    print(f"    ✅ outputs/{f}")
for f in os.listdir("images"):
    print(f"    🖼️  images/{f}")

print("\n  ➡️  To launch the interactive dashboard run:")
print("       streamlit run app.py\n")
