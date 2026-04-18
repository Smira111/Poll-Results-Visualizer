"""
preprocess.py
Cleans and preprocesses raw poll data.
"""

import pandas as pd
import numpy as np
import os


def load_and_clean(filepath: str) -> pd.DataFrame:
    """Load CSV, clean it, and return a ready-to-use DataFrame."""

    df = pd.read_csv(filepath)
    initial_rows = len(df)

    # 1. Remove duplicates
    df = df.drop_duplicates()
    print(f"  ✅ Removed {initial_rows - len(df)} duplicate rows.")

    # 2. Handle missing values
    missing_before = df.isnull().sum().sum()
    df["Satisfaction"] = pd.to_numeric(df["Satisfaction"], errors="coerce")
    df = df.dropna(subset=["Preferred_Tool", "Satisfaction"])
    df["Feedback"] = df["Feedback"].fillna("No feedback provided")
    df["Education"] = df["Education"].fillna("Not Specified")
    print(f"  ✅ Handled {missing_before} missing values.")

    # 3. Standardize text columns
    for col in ["Preferred_Tool", "Gender", "Region", "Age_Group",
                "Education", "Employment", "Fav_Platform", "Would_Recommend"]:
        df[col] = df[col].astype(str).str.strip().str.title()

    # 4. Convert types
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    df["Satisfaction"] = df["Satisfaction"].astype(int)

    # 5. Derived features
    df["Date"] = df["Timestamp"].dt.date
    df["Month"] = df["Timestamp"].dt.to_period("M").astype(str)
    df["Week"] = df["Timestamp"].dt.isocalendar().week.astype(int)
    df["Feedback_Length"] = df["Feedback"].astype(str).apply(len)
    df["Hour"] = df["Timestamp"].dt.hour
    df["Day_of_Week"] = df["Timestamp"].dt.day_name()

    print(f"  ✅ Final dataset: {len(df)} rows, {len(df.columns)} columns.")
    return df


if __name__ == "__main__":
    raw_path = os.path.join(os.path.dirname(__file__), "../data/poll_data.csv")
    out_path = os.path.join(os.path.dirname(__file__), "../data/cleaned_poll_data.csv")
    df = load_and_clean(raw_path)
    df.to_csv(out_path, index=False)
    print(f"\n✅ Cleaned data saved to {out_path}")
