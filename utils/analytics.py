"""All calculations. No Streamlit code here."""
import pandas as pd


def expenses(df):
    return df[df["Type"] == "Expense"]


def totals(df):
    income = df.loc[df["Type"] == "Income", "Amount"].sum()
    spent = expenses(df)["Amount"].sum()
    savings = income - spent
    rate = savings / income * 100 if income else None
    return {"income": income, "expense": spent, "savings": savings, "rate": rate}


def monthly_summary(df):
    table = df.pivot_table(index="Month", columns="Type", values="Amount",
                           aggfunc="sum", fill_value=0)
    table = table.reindex(columns=["Income", "Expense"], fill_value=0)
    table["Savings"] = table["Income"] - table["Expense"]
    return table.reset_index()


def by_category(df):
    return expenses(df).groupby("Category")["Amount"].sum().sort_values(ascending=False)


def top_merchants(df, n=10):
    return expenses(df).groupby("Description")["Amount"].sum().nlargest(n)


def percent_change(old, new):
    return (new - old) / old * 100 if old else None


def category_changes(df, first, second):
    old = by_category(df[df["Month"] == first])
    new = by_category(df[df["Month"] == second])
    table = pd.concat([old, new], axis=1, keys=[first, second]).fillna(0)
    table["Change"] = table[second] - table[first]
    return table.sort_values("Change", ascending=False)


def unusual_expenses(df, min_count=8):
    """IQR rule: flag amounts above Q3 + 1.5 * (Q3 - Q1).

    Limits are per category. Categories with few records use all expenses.
    """
    spent = expenses(df).copy()

    def limit(values):
        q1, q3 = values.quantile([0.25, 0.75])
        return q3 + 1.5 * (q3 - q1)

    overall = limit(spent["Amount"])
    limits = {name: limit(group) if len(group) >= min_count else overall
              for name, group in spent.groupby("Category")["Amount"]}
    spent["Limit"] = spent["Category"].map(limits)
    return spent[spent["Amount"] > spent["Limit"]].sort_values("Amount", ascending=False)
