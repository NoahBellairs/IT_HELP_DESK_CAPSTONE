"""
ISM2411 Capstone — IT Help Desk Tickets Analysis
Author: Noah Bellairs
Date:   12.06.2026

Business Questions:
  1. Which ticket types take longest, and which miss their deadline most?
  2. Which support channel has the happiest clients?
  3. Which day of the week is busiest, and did anything unusual happen in the fall?

AI Disclosure: ChatGPT was used for assistance with Python syntax,
 code explanation, debugging, and graph formatting. 
"""

import pandas as pd
import matplotlib.pyplot as plt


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
# Reason: tickets without an opened date cannot be used for time based analysis
df = df.dropna(subset=["opened_date"])

# Fix billed_amount: strip "$" and ",", convert to float
df["billed_amount"] = df["billed_amount"].str.replace("$", "", regex=False)
df["billed_amount"] = df["billed_amount"].str.replace(",", "", regex=False).astype(float)

# Keep negative billed amounts
# Reason: negative amounts may represent credits or billing adjustments

# Remove placeholder and invalid resolution hours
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

# Show satisfaction rating percentages by support channel
known_channels = df[df["channel"] != "Unknown"]

satisfaction_distribution = pd.crosstab(
    known_channels["channel"],
    known_channels["satisfaction"],
    normalize="index"
) * 100

print("\nSatisfaction Percentages by Support Channel:")
print(satisfaction_distribution.round(2))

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
).astype("boolean")

# Remove deadline status for Low and Medium priority tickets
df.loc[df["priority"].isin(["Low", "Medium"]), "missed_deadline"] = pd.NA

# Count missed deadlines by ticket category
missed_by_category = df[df["missed_deadline"]].groupby("category").size()
print("\nMissed Deadlines by Category:")
print(missed_by_category)

#Pt.1 Graph
avg_resolution.sort_values().plot(kind="barh")
plt.title("Average Resolution Time by Ticket Category")
plt.xlabel("Average Resolution Hours")
plt.ylabel("Ticket Category")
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

# Respone to question 1:
# The data shows that the "Security" category has the longest resolution time,
# and the network category has the highest number of missed deadlines.

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Which support channel has the happiest clients?

# Calculate average satisfaction by support channel
avg_satisfaction = known_channels.groupby("channel")["satisfaction"].mean()

print("\nAverage Satisfaction by Support Channel:")
print(avg_satisfaction)

# Graph 3: Satisfaction ratings by support channel
satisfaction_distribution.plot(
    kind="barh",
    stacked=True,
    color=["#c94b49", "#e99755", "#e7cc70",
           "#83b68a", "#34845a"]
)

plt.title("Customer Satisfaction Ratings by Support Channel")
plt.xlabel("Percentage of Survey Responses")
plt.ylabel("Support Channel")
plt.xlim(0, 100)
plt.legend(title="Rating", loc="upper center",
           bbox_to_anchor=(0.5, -0.15), ncol=5)
plt.tight_layout()
plt.savefig("charts/graph3_satisfaction_by_channel.png")
plt.show()

# Respone to question 2:
# The data shows that the "Chat" support channel has the highest average customer satisfaction rating.

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Which day of the week is busiest, and did anything unusual happen in the fall?

# Pt. 1 Which day of the week is busiest?
# Count tickets by day of the week
tickets_by_day = df["day_of_the_week"].value_counts()

print("\nTickets by Day of Week:")
print(tickets_by_day)

# Put the days in order
days = ["Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"]

#Pt. 2 Did anything unusual happen in the fall?
# Count tickets by month
tickets_by_month = df["month"].value_counts().sort_index()

print("\nTickets by Month:")
print(tickets_by_month)


# Pt. 1 Graph: Tickets by Day of the Week
tickets_by_day.reindex(days, fill_value=0).plot(kind="bar")

plt.title("Number of Tickets by Day of the Week")
plt.xlabel("Day of the Week")
plt.ylabel("Number of Tickets")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/graph4_tickets_by_day.png")
plt.show()

#Pt. 2 Graph: Tickets by Month
tickets_by_month.plot(kind="line", marker="o")

plt.title("Number of Tickets by Month")
plt.xlabel("Month")
plt.ylabel("Number of Tickets")

# Display month names
plt.xticks(range(1, 13),
           ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
           rotation=45)

# Highlight the fall months
plt.axvspan(8.5, 11.5, color="orange", alpha=0.15,
            label="Fall")

plt.legend()
plt.tight_layout()
plt.savefig("charts/graph5_tickets_by_month.png")
plt.show()

# [Write a one-sentence finding in a comment]

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")
