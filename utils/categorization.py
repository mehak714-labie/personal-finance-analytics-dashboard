"""Keyword rules. Add keywords here; earlier categories win."""
import re

RULES = {
    "Groceries": ["instamart", "blinkit", "zepto", "bigbasket", "dmart", "kirana"],
    "Food": ["swiggy", "zomato", "restaurant", "cafe", "dominos"],
    "Travel": ["uber", "ola", "rapido", "irctc", "metro", "petrol"],
    "Shopping": ["amazon", "myntra", "flipkart", "ajio"],
    "Bills": ["rent", "electricity", "recharge", "jio", "airtel", "broadband"],
    "Entertainment": ["netflix", "spotify", "bookmyshow", "hotstar"],
    "Education": ["udemy", "coursera", "college", "books"],
    "Health": ["pharmacy", "hospital", "clinic", "apollo"],
}


def categorize(description):
    text = description.lower()
    for category, words in RULES.items():
        # \b matches whole words only, so "ola" does not match "cola"
        if any(re.search(rf"\b{re.escape(w)}\b", text) for w in words):
            return category
    return "Other"


def add_categories(df):
    df = df.copy()
    df["Category"] = df["Description"].apply(categorize)
    df.loc[df["Type"] == "Income", "Category"] = "Income"
    return df
