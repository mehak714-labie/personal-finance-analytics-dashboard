# Personal Finance Analytics Dashboard

A Streamlit app that cleans a transaction CSV, categorizes expenses and shows where the money went.

## Features
- Data cleaning with a report of removed rows
- Keyword-based categorization
- KPIs, Plotly charts, filters and month comparison
- IQR-based unusual expense detection
- Rule-based text insights (no machine learning)

## Run
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## CSV format
```
Date,Description,Amount,Type
03-01-2026,SWIGGY ORDER,250,Debit
```
Dates: DD-MM-YYYY, DD/MM/YYYY or YYYY-MM-DD. Type: Debit/Credit, Dr/Cr or Expense/Income.

## Structure
- `app.py`: interface
- `utils/`: cleaning, categorization, analytics, insights
- `data/`: fictional sample data (rebuild with `python generate_data.py`)

## Privacy
Run locally, data stays on your computer. On a hosted deployment, uploads are sent to the hosting server. The app's code does not save them. No banking credentials are needed.

## Limitations
- Identical rows are treated as duplicates, even if both purchases were real.
- Bank-specific layouts (separate debit and credit columns) are not supported.
- Every credit counts as income and every debit as an expense, including refunds and transfers.
- Partial months are compared as they are.
- INR only.

## Screenshots
Add to `screenshots/`: Overview, Expense analysis, Monthly comparison, Unusual expenses.
