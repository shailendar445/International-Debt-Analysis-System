# 🌍 International Debt Analysis System

> **GUVI-HCL Capstone Project** | Finance Analytics & Global Economic Data Analysis

---

## 📁 Project Structure

```
international_debt_analysis/
├── data/
│   ├── international_debt.csv      ← Raw dataset (download from Kaggle)
│   └── cleaned_debt.csv            ← Generated after preprocessing
├── scripts/
│   ├── data_preprocessing.py       ← Phase 1: Clean & preprocess
│   ├── eda_analysis.py             ← Phase 2: EDA & plots
│   └── db_insert.py                ← Phase 3: MySQL setup & insertion
├── sql/
│   └── queries.sql                 ← All 30 SQL analytical queries
├── app/
│   └── dashboard.py                ← Phase 4: Streamlit dashboard
├── outputs/
│   └── plots/                      ← Saved EDA charts
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Install Dependencies
```bash
pip install pandas numpy matplotlib seaborn plotly streamlit mysql-connector-python sqlalchemy jupyter
```

### 2. Download Dataset
- Go to: https://www.kaggle.com/datasets/theworldbank/world-bank-intl-debt
- Download CSV and place it at: `data/international_debt.csv`

### 3. Setup MySQL
- Install MySQL on your system
- Open MySQL Workbench or terminal
- Update `DB_CONFIG` in both `db_insert.py` and `dashboard.py` with your credentials

---

## 🚀 How to Run (Step by Step)

### Phase 1 – Data Preprocessing
```bash
python scripts/data_preprocessing.py
```

### Phase 2 – EDA Analysis
```bash
python scripts/eda_analysis.py
```

### Phase 3 – Load into MySQL
```bash
python scripts/db_insert.py
```

### Phase 4 – Run SQL Queries
- Open MySQL Workbench
- Open and run: `sql/queries.sql`

### Phase 5 – Launch Dashboard
```bash
streamlit run app/dashboard.py
```

---

## 🗄️ Database Schema

```
countries (country_id PK, country_code, country_name)
    ↕ FK
debt_data (debt_id PK, country_id FK, indicator_id FK, debt_value)
    ↕ FK
indicators (indicator_id PK, indicator_code, indicator_name)
```

---

## 📊 Key Insights Generated

- Top 10 most indebted countries globally
- Indicator-wise debt distribution
- Country % contribution to global debt
- Debt categorization (High / Medium / Low)
- Most dominant debt indicator per country

---

## 🛠️ Tech Stack

| Category        | Tools Used                          |
|-----------------|-------------------------------------|
| Language        | Python 3.x                          |
| Data Processing | Pandas, NumPy                       |
| Visualization   | Matplotlib, Seaborn, Plotly         |
| Database        | MySQL                               |
| Dashboard       | Streamlit                           |
| IDE             | VS Code / Jupyter Notebook          |

---

## 👨‍💻 Author
GUVI-HCL Capstone Project – International Debt Analysis System
