import pandas as pd
import plotly.express as px
import streamlit as st

from utils import analytics as an
from utils.categorization import add_categories
from utils.data_cleaning import load_and_clean
from utils.insights import monthly_insights

st.set_page_config(page_title="Personal Finance Dashboard", page_icon="💰", layout="wide")
st.title("Personal Finance Analytics Dashboard")


def money(value):
    return f"-₹{-value:,.0f}" if value < 0 else f"₹{value:,.0f}"


upload = st.sidebar.file_uploader("Upload transactions (CSV)", type="csv")
st.sidebar.caption("Columns: Date (DD-MM-YYYY), Description, Amount, Type (Debit/Credit)")
try:
    data, report = load_and_clean(upload or "data/sample_transactions.csv")
except (ValueError, FileNotFoundError) as error:
    st.error(str(error))
    st.stop()
data = add_categories(data)
if upload is None:
    st.info("Showing fictional sample data. Upload a CSV to analyze your own.")
with st.expander("Data cleaning report"):
    st.write(report)

# Filters
st.sidebar.header("Filters")
first_day, last_day = data["Date"].min().date(), data["Date"].max().date()
dates = st.sidebar.date_input("Date range", (first_day, last_day), first_day, last_day)
months = st.sidebar.multiselect("Month (empty = all)", sorted(data["Month"].unique()))
categories = st.sidebar.multiselect(
    "Expense category (empty = all)", sorted(an.expenses(data)["Category"].unique()))
kind = st.sidebar.selectbox("Transaction type", ["All", "Income", "Expense"])

view = data
if len(dates) == 2:
    view = view[view["Date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]
if months:
    view = view[view["Month"].isin(months)]
if categories:  # income stays, so savings remain meaningful
    view = view[view["Category"].isin(categories) | (view["Type"] == "Income")]
if kind != "All":
    view = view[view["Type"] == kind]
if view.empty:
    st.warning("No transactions match these filters.")
    st.stop()

overview, analysis, compare, explorer, unusual = st.tabs(
    ["Overview", "Expense analysis", "Monthly comparison", "Transactions", "Unusual expenses"])
spent = an.expenses(view)
summary = an.monthly_summary(view)

with overview:
    t = an.totals(view)
    a, b, c = st.columns(3)
    a.metric("Total income", money(t["income"]))
    b.metric("Total expenses", money(t["expense"]))
    c.metric("Savings (income minus expenses)", money(t["savings"]))
    d, e, f = st.columns(3)
    d.metric("Savings rate", "N/A" if t["rate"] is None else f"{t['rate']:.1f}%")
    e.metric("Average monthly spending", money(t["expense"] / len(summary)))
    f.metric("Largest expense", money(spent["Amount"].max()) if len(spent) else "N/A")
    st.plotly_chart(px.bar(summary, x="Month", y=["Income", "Expense"],
                           barmode="group", title="Income vs expenses"))
    st.plotly_chart(px.line(summary, x="Month", y="Savings", markers=True,
                            title="Savings trend"))
    st.subheader("Insights")
    month = st.selectbox("Insights for", sorted(view["Month"].unique(), reverse=True))
    st.caption("Uses the full month and ignores filters.")
    for line in monthly_insights(data, month):
        st.markdown(f"- {line}")

with analysis:
    if spent.empty:
        st.info("No expenses in the current selection.")
    else:
        cats = an.by_category(view).reset_index()
        st.plotly_chart(px.bar(cats, x="Category", y="Amount", title="Spending by category"))
        st.plotly_chart(px.line(summary, x="Month", y="Expense", markers=True,
                                title="Monthly spending"))
        merchants = an.top_merchants(view).sort_values().reset_index()
        st.plotly_chart(px.bar(merchants, x="Amount", y="Description",
                               orientation="h", title="Top merchants"))
        st.plotly_chart(px.histogram(spent, x="Amount", nbins=40,
                                     title="Distribution of expense amounts"))
        daily = spent.groupby("Date")["Amount"].sum().reset_index()
        st.plotly_chart(px.bar(daily, x="Date", y="Amount", title="Daily spending"))
        weekly = spent.resample("W", on="Date")["Amount"].sum().reset_index()
        st.plotly_chart(px.line(weekly, x="Date", y="Amount", title="Weekly spending"))
        order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        week = spent.groupby(spent["Date"].dt.day_name())["Amount"].sum()
        week = week.reindex(order, fill_value=0).reset_index()
        st.plotly_chart(px.bar(week, x="Date", y="Amount", title="Total spending by weekday"))
        st.subheader("Highest transactions")
        st.dataframe(spent.nlargest(10, "Amount")[["Date", "Description", "Category", "Amount"]],
                     hide_index=True)

with compare:
    all_months = sorted(data["Month"].unique())
    if len(all_months) < 2:
        st.info("At least two months of data are needed.")
    else:
        st.caption("Compares full months and ignores filters.")
        left, right = st.columns(2)
        first = left.selectbox("From", all_months, index=len(all_months) - 2)
        second = right.selectbox("To", all_months, index=len(all_months) - 1)
        old = an.totals(data[data["Month"] == first])
        new = an.totals(data[data["Month"] == second])
        for col, key, label in zip(st.columns(3), ["expense", "income", "savings"],
                                   ["Expenses", "Income", "Savings"]):
            diff = new[key] - old[key]
            col.metric(label, money(new[key]), f"{diff:+,.0f}",
                       delta_color="inverse" if key == "expense" else "normal")
        change = an.percent_change(old["expense"], new["expense"])
        if change is None:
            st.write("Percentage change is unavailable: the first month has no expenses.")
        else:
            st.write(f"Spending changed by **{change:+.1f}%** from {first} to {second}.")
        st.dataframe(an.category_changes(data, first, second))

with explorer:
    search = st.text_input("Search description")
    table = view[view["Description"].str.contains(search, case=False, regex=False)]
    st.dataframe(table[["Date", "Description", "Category", "Amount", "Type"]], hide_index=True,
                 column_config={"Date": st.column_config.DateColumn(format="DD-MM-YYYY")})

with unusual:
    st.caption("An expense is flagged if it is above Q3 + 1.5 × IQR for its category "
               "(for all expenses if the category has fewer than 8 records). "
               "Flagged does not mean wrong or fraudulent.")
    flagged = an.unusual_expenses(data)
    flagged = flagged[flagged.index.isin(view.index)]
    if flagged.empty:
        st.info("No unusual expenses in the current selection.")
    else:
        st.dataframe(flagged[["Date", "Description", "Category", "Amount", "Limit"]],
                     hide_index=True)
