# 📊 Poll Results Visualizer

> An end-to-end survey analytics project for aspiring Data Analysts, Business Analysts, and Research Analysts — built to showcase real-world data science skills for placements and internships.

---

## 🧭 Overview

The **Poll Results Visualizer** is an interactive data analytics project that takes raw poll/survey responses and turns them into meaningful visual insights through a dynamic Streamlit dashboard. It demonstrates the full data pipeline: data generation → cleaning → EDA → visualization → deployment.

---

## 🚨 Problem

Organizations collect thousands of survey responses, but analyzing them manually is:
- Time-consuming and error-prone
- Hard to communicate to non-technical stakeholders
- Difficult to filter by demographics in real-time

---

## ✅ Solution

A Python-powered, Streamlit-deployed dashboard that:
- Loads any CSV poll dataset (or generates synthetic data automatically)
- Cleans and preprocesses data automatically
- Provides interactive filters (region, age, gender, tool, satisfaction)
- Generates rich charts: bar, pie, donut, histogram, box, scatter, heatmap, line, word cloud
- Computes KPIs: avg satisfaction, top preferences, recommendation rate

---

## ✨ Features

| Feature | Details |
|---|---|
| 🎛️ Dynamic Filters | Region, Age Group, Gender, Tool, Satisfaction range |
| 🗳️ Vote Analysis | Bar + Pie charts per question/option with % share |
| 😊 Satisfaction Analysis | Histogram, box plot, scatter, group averages |
| 📈 Trend Analysis | Monthly/Weekly/Daily response volume, heatmap |
| 🗺️ Demographics | Regional charts, cross-tab heatmaps, stacked bars |
| 💬 Feedback | Word cloud + top word frequency bar chart |
| 📋 Raw Data | Paginated table + CSV download |
| 📂 Upload CSV | Plug in your own Google Forms export |

---

## 🛠️ Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.10+ |
| Data | Pandas, NumPy |
| Visualization | Plotly, Matplotlib, Seaborn, WordCloud |
| Dashboard | Streamlit |
| Data Source | Synthetic (built-in) / Google Forms CSV / Any CSV |

---

## 📁 Folder Structure

```
Poll-Results-Visualizer/
│
├── data/                   # Raw and cleaned datasets
│   ├── poll_data.csv
│   └── cleaned_poll_data.csv
│
├── src/                    # Core modules
│   ├── generate_data.py    # Synthetic data generator
│   ├── preprocess.py       # Data cleaning pipeline
│   └── analysis.py         # Analytics functions
│
├── outputs/                # CSV exports (vote share, trends, etc.)
├── images/                 # Static chart screenshots
├── notebooks/              # Jupyter notebooks for EDA
│
├── app.py                  # ⭐ Streamlit dashboard
├── main.py                 # CLI pipeline runner
├── requirements.txt
└── README.md
```

---

## 🚀 How to Run

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/Poll-Results-Visualizer.git
cd Poll-Results-Visualizer
pip install -r requirements.txt
```

### 2. Generate Data + Static Charts (Optional)

```bash
python main.py
```

### 3. Launch Dashboard

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 📊 Key Results

- 500+ synthetic survey responses across 5 regions, 5 age groups, 6 tools
- Bar / Pie / Stacked charts for vote distribution
- Satisfaction analysis by demographics with error bars
- Word cloud from open-ended feedback
- Monthly trend lines showing response volume over 12 months

---

## 📸 Screenshots

> Add your screenshots to `/images/` and reference them here after running the project.

---

## 🔭 Future Improvements

- Live polling integration via Google Forms API
- Sentiment analysis on open-ended text using NLTK/VADER
- Power BI embedded dashboard
- Real-time result streaming
- Multi-question support with dynamic routing

---

## 🏷️ Tags

`python` `data-science` `survey-analysis` `streamlit` `plotly` `pandas` `data-visualization` `poll` `eda` `portfolio-project`

---

## 👤 Author

Built for placement & internship portfolios. Feel free to fork and customize!
