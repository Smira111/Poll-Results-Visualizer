"""
generate_data.py
Generates synthetic poll/survey data for the Poll Results Visualizer project.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_poll_data(n=500, seed=42):
    np.random.seed(seed)
    random.seed(seed)

    # ── Config ──────────────────────────────────────────────────────────────
    age_groups   = ["18-24", "25-34", "35-44", "45-54", "55+"]
    genders      = ["Male", "Female", "Non-binary", "Prefer not to say"]
    regions      = ["North", "South", "East", "West", "Central"]
    tools        = ["Python", "R", "Excel", "Tableau", "Power BI", "SQL"]
    edu_levels   = ["High School", "Bachelor's", "Master's", "PhD"]
    emp_status   = ["Student", "Employed", "Self-Employed", "Unemployed"]
    platforms    = ["LinkedIn", "Instagram", "Twitter/X", "YouTube", "Reddit"]

    feedbacks = [
        "Very useful and informative!", "Needs improvement in documentation.",
        "Great experience overall.", "The interface could be simpler.",
        "Loved the real-world examples.", "Too advanced for beginners.",
        "Perfect for data science learners.", "Would recommend to others!",
        "Some features are missing.", "Excellent content quality.",
        "Very helpful for my career.", "A bit slow but accurate.",
        "Intuitive and beginner friendly.", "Needs more practice datasets.",
        "Outstanding visualizations!", "Good but could add more tutorials.",
        "Helped me land my internship!", "Sometimes crashes on large data.",
        "Clean UI and fast results.", "Looking forward to future updates.",
    ]

    # ── Probability weights for realistic skew ───────────────────────────────
    age_weights  = [0.30, 0.28, 0.20, 0.14, 0.08]
    tool_weights = [0.35, 0.18, 0.20, 0.10, 0.10, 0.07]
    reg_weights  = [0.22, 0.20, 0.20, 0.20, 0.18]

    start = datetime(2024, 1, 1)

    data = {
        "Respondent_ID":   [f"R{str(i+1).zfill(4)}" for i in range(n)],
        "Timestamp":       [start + timedelta(
                                days=np.random.randint(0, 365),
                                hours=np.random.randint(0, 24),
                                minutes=np.random.randint(0, 60)
                            ) for _ in range(n)],
        "Age_Group":       np.random.choice(age_groups, n, p=age_weights),
        "Gender":          np.random.choice(genders, n, p=[0.48, 0.44, 0.05, 0.03]),
        "Region":          np.random.choice(regions, n, p=reg_weights),
        "Education":       np.random.choice(edu_levels, n, p=[0.15, 0.45, 0.30, 0.10]),
        "Employment":      np.random.choice(emp_status, n, p=[0.35, 0.40, 0.15, 0.10]),
        "Preferred_Tool":  np.random.choice(tools, n, p=tool_weights),
        "Satisfaction":    np.random.choice([1, 2, 3, 4, 5], n, p=[0.05, 0.10, 0.20, 0.35, 0.30]),
        "Fav_Platform":    np.random.choice(platforms, n, p=[0.28, 0.22, 0.20, 0.18, 0.12]),
        "Would_Recommend": np.random.choice(["Yes", "No", "Maybe"], n, p=[0.65, 0.10, 0.25]),
        "Feedback":        [random.choice(feedbacks) for _ in range(n)],
    }

    df = pd.DataFrame(data)

    # ── Inject ~3% missing values to make cleaning realistic ─────────────────
    for col in ["Satisfaction", "Feedback", "Education"]:
        mask = np.random.choice([True, False], n, p=[0.03, 0.97])
        df.loc[mask, col] = np.nan

    # ── Inject ~2% duplicates ────────────────────────────────────────────────
    dupe_idx = np.random.choice(df.index, size=int(n * 0.02), replace=False)
    df = pd.concat([df, df.loc[dupe_idx]], ignore_index=True)

    return df


if __name__ == "__main__":
    df = generate_poll_data()
    df.to_csv("../data/poll_data.csv", index=False)
    print(f"✅ Dataset generated: {len(df)} rows saved to data/poll_data.csv")
    print(df.head())
