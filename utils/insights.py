"""Plain-text insights built from calculated values."""
import pandas as pd

from utils.analytics import by_category, category_changes, expenses, percent_change, totals


def monthly_insights(df, month):
    current = df[df["Month"] == month]
    spent = expenses(current)
    if spent.empty:
        return ["No expenses were recorded in this month."]

    categories = by_category(current)
    biggest = spent.loc[spent["Amount"].idxmax()]
    lines = [
        f"{categories.index[0]} was your highest spending category (₹{categories.iloc[0]:,.0f}).",
        f"Your largest expense was ₹{biggest['Amount']:,.0f} at {biggest['Description']}.",
    ]

    previous = str(pd.Period(month, freq="M") - 1)
    before = df[df["Month"] == previous]
    if before.empty:
        return lines + ["There is no data for the previous month to compare with."]

    now, old = totals(current), totals(before)
    change = percent_change(old["expense"], now["expense"])
    if change is not None:
        word = "increased" if change >= 0 else "decreased"
        lines.append(f"Total spending {word} by {abs(change):.1f}% compared with {previous}.")

    changes = category_changes(df, previous, month)
    top = changes.iloc[0]
    if top["Change"] > 0:
        lines.append(f"{changes.index[0]} had the biggest increase (₹{top['Change']:,.0f}).")
    low = changes.iloc[-1]
    if low["Change"] < 0:
        lines.append(f"{changes.index[-1]} had the biggest decrease (₹{-low['Change']:,.0f}).")

    if now["rate"] is not None and old["rate"] is not None:
        points = now["rate"] - old["rate"]
        word = "improved" if points >= 0 else "fell"
        lines.append(f"Your savings rate {word} by {abs(points):.1f} percentage points.")
    return lines
