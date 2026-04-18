"""
analysis.py
Computes all poll analytics needed by the dashboard and notebooks.
"""

import pandas as pd
import numpy as np


def vote_share(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Returns count + percentage for each unique value in col."""
    counts = df[col].value_counts().reset_index()
    counts.columns = [col, "Count"]
    counts["Percentage"] = (counts["Count"] / counts["Count"].sum() * 100).round(2)
    return counts


def avg_satisfaction_by(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    return (
        df.groupby(group_col)["Satisfaction"]
        .agg(["mean", "count", "std"])
        .reset_index()
        .rename(columns={"mean": "Avg_Satisfaction", "count": "Responses", "std": "Std_Dev"})
        .sort_values("Avg_Satisfaction", ascending=False)
        .round(2)
    )


def trend_over_time(df: pd.DataFrame, freq: str = "M") -> pd.DataFrame:
    """Daily / Monthly / Weekly submission counts."""
    ts = df.set_index("Timestamp").resample(freq).size().reset_index()
    ts.columns = ["Period", "Responses"]
    return ts


def cross_tab(df: pd.DataFrame, row: str, col: str) -> pd.DataFrame:
    return pd.crosstab(df[row], df[col])


def summary_stats(df: pd.DataFrame) -> dict:
    return {
        "total_responses":     int(len(df)),
        "avg_satisfaction":    round(float(df["Satisfaction"].mean()), 2),
        "top_tool":            df["Preferred_Tool"].mode()[0],
        "top_region":          df["Region"].mode()[0],
        "recommend_pct":       round(
            float((df["Would_Recommend"] == "Yes").sum() / len(df) * 100), 1
        ),
        "most_active_day":     df["Day_of_Week"].mode()[0],
    }
