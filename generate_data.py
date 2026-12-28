"""Create fictional sample data with a few deliberate errors."""
import random

import pandas as pd

random.seed(42)
MERCHANTS = [("SWIGGY ORDER", 150, 600), ("ZOMATO ONLINE", 150, 700),
             ("UBER TRIP", 100, 450), ("OLA CABS", 80, 400),
             ("AMAZON PURCHASE", 300, 1500), ("MYNTRA FASHION", 500, 1800),
             ("BOOKMYSHOW", 200, 600), ("APOLLO PHARMACY", 100, 900),
             ("UDEMY COURSE", 399, 799), ("SHARMA KIRANA STORE", 50, 500)]
rows = []


def add(month, day, description, amount, kind="Debit"):
    rows.append([f"{day:02d}-{month:02d}-2026", description, str(amount), kind])


for month in range(1, 7):
    add(month, 1, "MONTHLY STIPEND", 30000, "Credit")
    add(month, 3, "RENT PAYMENT", 8000)
    add(month, 7, "ELECTRICITY BILL", random.randint(800, 1600))
    add(month, 10, "JIO RECHARGE", 299)
    add(month, 12, "NETFLIX SUBSCRIPTION", 199)
    for _ in range(30):
        name, low, high = random.choice(MERCHANTS)
        add(month, random.randint(1, 28), name, random.randint(low, high))

add(4, 18, "AMAZON PURCHASE", 18999)
add(6, 9, "APOLLO HOSPITAL", 12500)
df = pd.DataFrame(rows, columns=["Date", "Description", "Amount", "Type"])
df.loc[5, "Amount"] = ""
df.loc[12, "Amount"] = "₹1,250.00"
df.loc[20, "Amount"] = "abc"
df.loc[28, "Description"] = ""
df.loc[42, "Date"] = "31-02-2026"
df = pd.concat([df, df.iloc[[8, 15, 25]]])
df.to_csv("data/sample_transactions.csv", index=False)
print(f"Saved {len(df)} rows")
