"""
ISM2411 Capstone — IT Help Desk Tickets Analysis
Author: Noah Bellairs
Date:   12.06.2026

Business Questions:
  1. Which ticket types take longest, and which miss their deadline most?
  2. Which support channel has the happiest clients?
  3. Which day of the week is busiest, and did anything unusual happen in the fall?

AI Disclosure: ChatGPT was used for assistance with Python syntax,
 code explanation, and debugging. As well as for graph syntax and formatting.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_it_helpdesk.csv"   # ← your dataset's file
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN ──────────────────────────────────────────────────
# Every decision is documented with a comment explaining what it does and why.

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Parse opened_date — coerce bad dates to NaT
df["opened_date"] = pd.to_datetime(df["opened_date"], errors="coerce")

# Drop rows missing essential identifiers
# Reason: cannot attribute revenue without an order date
df = df.dropna(subset=["opened_date"])

# Fix billed_amount: strip "$" and ",", convert to float
df["billed_amount"] = df["billed_amount"].str.replace("$", "", regex=False)
df["billed_amount"] = df["billed_amount"].str.replace(",", "", regex=False).astype(float)

# Keep negative billed amounts
# Reason: negative amounts may represent credits or billing adjustments

# Remove impossible values that describe() reveals
# Reason: a quantity of 9999 is a placeholder someone typed, not a real order
df = df[df["resolution_hours"] != 9999]

# No missing resolution hours were found, no replacement needed

#Fill missing channel values with "Unknown"
# Reason: keeps tickets that are missing channel information
df["channel"] = df["channel"].fillna("Unknown")

# Fix category typos: case and spaces  and make capitalization consistent
# then fix category spelling mistakes
df["category"] = df["category"].str.strip().str.title()
df["category"] = df["category"].replace(
    {"Netwrok": "Network", "Hard Ware": "Hardware"}
)

# Remove duplicates
# Reason: each ticket should only appear once
df = df.drop_duplicates(subset=['ticket_id'])
print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────

# The day of the week each ticket was opened
df["day_of_the_week"] = df["opened_date"].dt.day_name()

# The month the ticket was opened
df["month"] = df["opened_date"].dt.month

# The quarter each ticket was openned
df["quarter"] = df["opened_date"].dt.quarter

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────

# Show basic descriptive statistics for numeric columns
print("\nDescriptive stats (clean):")
print(df.describe())

# Show counts of tickets by category
print("\nTickets by Category:")
print(df["category"].value_counts())

# Show the number ofo tickets by priority
print("\nTickets by Priority:")
print(df["priority"].value_counts())

# Show the number of tickets by day of the week
print("\nTickets by Day of Week:")
print(df["day_of_the_week"].value_counts())

# Show average resolution time
print("\nAverage Resolution Hours:")
print(df["resolution_hours"].mean())

# Show average customer satisfaction
print("\nAverage Satisfaction:")
print(df["satisfaction"].mean())

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# Which ticket types take longest, and which miss their deadline most?

# Pt. 1 Average resolution time by category
avg_resolution = df.groupby("category")["resolution_hours"].mean()
print("\nAverage Resolution Hours by Category:")
print(avg_resolution)
# Pt. 2 Missed deadlines by category

# Identify tickets that missed their deadline
df["missed_deadline"] = (
    ((df["priority"] == "High") & (df["resolution_hours"] > 8)) |
    ((df["priority"] == "Critical") & (df["resolution_hours"] > 4))
)
# Count missed deadlines by ticket category
missed_by_category = df[df["missed_deadline"]].groupby("category").size()
print("\nMissed Deadlines by Category:")
print(missed_by_category)
#Pt.1 Graph
avg_resolution.plot(kind="bar", title="Average Resolution Time by Ticket Category")

plt.xlabel("Ticket Category")
plt.ylabel("Average Resolution Hours")
plt.tight_layout()
plt.savefig("charts/graph1_resolution_by_category.png")
plt.show()


#Pt.2 Graph
missed_by_category.plot(
    kind="bar",
    title="Missed Deadlines by Ticket Category"
)

plt.xlabel("Ticket Category")
plt.ylabel("Number of Missed Deadlines")
plt.tight_layout()
plt.savefig("charts/graph2_missed_deadlines.png")
plt.show()

# [Write a one-sentence finding in a comment]

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Which ticket types take longest, and which miss their deadline most?
# [Your analysis code here]
# [Your chart code here — with title, axis labels, savefig, show]
# [Write a one-sentence finding in a comment]

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Which ticket types take longest, and which miss their deadline most?
# [Your analysis code here]
# [Your chart code here — with title, axis labels, savefig, show]
# [Write a one-sentence finding in a comment]

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
##df.to_csv("data/clean_data.csv", index=False)
#print("\nCapstone complete. Clean data saved to data/clean_data.csv")
