"""Load a transaction CSV and turn it into clean, typed data."""
import numpy as np
import pandas as pd

ALIASES = {
    "Date": ["date", "txn date", "transaction date"],
    "Description": ["description", "merchant", "narration"],
    "Amount": ["amount"],
    "Type": ["type", "transaction type"],
}
TYPES = {"debit": "Expense", "dr": "Expense", "expense": "Expense",
         "credit": "Income", "cr": "Income", "income": "Income"}


def load_and_clean(source):
    """Return (clean_df, report). Raise ValueError with a readable message."""
    try:
        raw = pd.read_csv(source, dtype=str, encoding="utf-8-sig")
    except pd.errors.EmptyDataError:
        raise ValueError("The file is empty.")
    except (pd.errors.ParserError, UnicodeDecodeError):
        raise ValueError("Could not read the file. Save it as a UTF-8 CSV.")

    lookup = {str(c).strip().lower(): c for c in raw.columns}
    columns, missing = {}, []
    for name, options in ALIASES.items():
        found = next((lookup[o] for o in options if o in lookup), None)
        if found is None:
            missing.append(name)
        else:
            columns[name] = raw[found]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    df = pd.DataFrame(columns).fillna("").apply(lambda col: col.str.strip())

    # Day-first (31-01-2026 or 31/01/2026), or ISO (2026-01-31)
    dates = df["Date"].str.replace("/", "-", regex=False)
    df["Date"] = pd.to_datetime(dates, format="%d-%m-%Y", errors="coerce").fillna(
        pd.to_datetime(dates, format="%Y-%m-%d", errors="coerce"))

    amounts = df["Amount"].str.replace(r"₹|,|\s", "", regex=True)
    df["Amount"] = pd.to_numeric(amounts, errors="coerce").abs()
    df["Amount"] = df["Amount"].replace([0, np.inf], np.nan)

    df["Type"] = df["Type"].str.lower().map(TYPES)
    df["Description"] = df["Description"].replace("", "Unknown")
    df["Description"] = df["Description"].str.upper().str.split().str.join(" ")

    valid = df[["Date", "Amount", "Type"]].notna().all(axis=1)
    clean = df[valid].drop_duplicates()
    report = {"Rows read": len(df),
              "Invalid rows removed": int((~valid).sum()),
              "Duplicates removed": int(valid.sum() - len(clean)),
              "Rows kept": len(clean)}
    if clean.empty:
        raise ValueError("No valid transactions found. Check dates, amounts and types.")
    clean = clean.sort_values("Date").reset_index(drop=True)
    clean["Month"] = clean["Date"].dt.strftime("%Y-%m")
    return clean, report
