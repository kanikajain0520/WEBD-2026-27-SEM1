"""Building Energy Consumption Analysis.

Loads building_energy_consumption.csv, cleans missing values, computes
consumption metrics and outliers, and exports building_energy_consumption_cleaned.csv.
"""

# ==========================================
# Cell 1: Import libraries
# ==========================================
import pandas as pd
import numpy as np

# Show the full table in the terminal
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

# ==========================================
# Cell 2: Load the data
# ==========================================
df = pd.read_csv("building_energy_consumption.csv")

print("First 5 rows - df.head():")
print(df.head())
print("\nLast 5 rows - df.tail():")
print(df.tail())
print("\nRows and columns:", df.shape)

# ==========================================
# Cell 3: Check missing values and duplicates
# ==========================================
print("Missing values in each column:")
print(df.isnull().sum())
print("\nDuplicate rows:", df.duplicated().sum())

# ==========================================
# Cell 4: Clean the data
# ==========================================
# Make a copy so the original data stays safe
df_cleaned = df.copy()

# List of all building names
buildings = list(df_cleaned["Building"].unique())

# Find the median Units_kWh of each building
medians = {}
for b in buildings:
    medians[b] = df_cleaned[df_cleaned["Building"] == b]["Units_kWh"].median()

# Go through every row: if Units_kWh is missing, fill it with that building's median
for i in range(len(df_cleaned)):
    if pd.isnull(df_cleaned.at[i, "Units_kWh"]):
        building_name = df_cleaned.at[i, "Building"]
        df_cleaned.at[i, "Units_kWh"] = medians[building_name]

print("Missing values after cleaning:")
print(df_cleaned.isnull().sum())
print("Rows after cleaning:", len(df_cleaned))

# ==========================================
# Cell 5: Fix the Date column and add Month and Weekday
# ==========================================
df_cleaned["Date"] = pd.to_datetime(df_cleaned["Date"])
df_cleaned["Month"] = df_cleaned["Date"].dt.month_name()
df_cleaned["Weekday"] = df_cleaned["Date"].dt.day_name()

print("Cleaned data - df_cleaned.head():")
print(df_cleaned.head())

# ==========================================
# Cell 6: Total and average consumption
# ==========================================
total = df_cleaned["Units_kWh"].sum()
average = df_cleaned["Units_kWh"].mean()

print("Total energy (kWh):", round(total, 2))
print("Average energy (kWh):", round(average, 2))

# ==========================================
# Cell 7: Total consumption of each building and ranking
# ==========================================
# Find the total kWh of each building
building_total = {}
for b in buildings:
    building_total[b] = df_cleaned[df_cleaned["Building"] == b]["Units_kWh"].sum()

# Sort the buildings from highest to lowest
ranking = sorted(building_total, key=building_total.get, reverse=True)

print("Building ranking:")
rank = 1
for b in ranking:
    print(rank, "-", b, ":", round(building_total[b], 2), "kWh")
    rank = rank + 1

print("\nHighest consuming building:", ranking[0])
print("Lowest consuming building:", ranking[-1])

# ==========================================
# Cell 8: Top 10 highest consumption dates
# ==========================================
# Add up the kWh of all buildings on each date
date_total = df_cleaned.groupby("Date")["Units_kWh"].sum()

print("Top 10 dates:")
print(date_total.sort_values(ascending=False).head(10).round(2))

# ==========================================
# Cell 9: Monthly consumption
# ==========================================
months = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]

print("Total consumption of each month:")
for m in months:
    month_total = df_cleaned[df_cleaned["Month"] == m]["Units_kWh"].sum()
    print(m, ":", round(month_total, 2))

print("\nMonthly consumption of each building:")
for b in buildings:
    print("\n", b)
    for m in months:
        value = df_cleaned[(df_cleaned["Building"] == b) & (df_cleaned["Month"] == m)]["Units_kWh"].sum()
        print("  ", m, ":", round(value, 2))

# ==========================================
# Cell 10: Weekday consumption
# ==========================================
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

print("Average kWh on each weekday:")
for d in days:
    day_average = df_cleaned[df_cleaned["Weekday"] == d]["Units_kWh"].mean()
    print(d, ":", round(day_average, 2))

# ==========================================
# Cell 11: Peak vs off-peak usage
# ==========================================
for period in ["Peak", "Off-Peak"]:
    period_data = df_cleaned[df_cleaned["Usage_Period"] == period]["Units_kWh"]
    print(period, "- Total:", round(period_data.sum(), 2), "| Average:", round(period_data.mean(), 2))

peak_avg = df_cleaned[df_cleaned["Usage_Period"] == "Peak"]["Units_kWh"].mean()
offpeak_avg = df_cleaned[df_cleaned["Usage_Period"] == "Off-Peak"]["Units_kWh"].mean()

if peak_avg > offpeak_avg:
    print("\nPeak hours use more energy.")
else:
    print("\nOff-peak hours use more energy.")

# ==========================================
# Cell 12: Consumption per occupant
# ==========================================
df_cleaned["kWh_per_Occupant"] = df_cleaned["Units_kWh"] / df_cleaned["Occupants"].replace(0, np.nan)

print("Average kWh per occupant:", round(df_cleaned["kWh_per_Occupant"].mean(), 2))
print()
for b in buildings:
    value = df_cleaned[df_cleaned["Building"] == b]["kWh_per_Occupant"].mean()
    print(b, ":", round(value, 2))

# ==========================================
# Cell 13: NumPy statistics
# ==========================================
units = np.array(df_cleaned["Units_kWh"])

print("Median:", round(np.median(units), 2))
print("Variance:", round(np.var(units), 2))
print("Standard deviation:", round(np.std(units), 2))

# ==========================================
# Cell 14: Find outliers (IQR method)
# ==========================================
q1 = np.percentile(units, 25)
q3 = np.percentile(units, 75)
iqr = q3 - q1

low = q1 - 1.5 * iqr
high = q3 + 1.5 * iqr

print("Q1:", round(q1, 2), "| Q3:", round(q3, 2), "| IQR:", round(iqr, 2))
print("Lower limit:", round(low, 2), "| Upper limit:", round(high, 2))

# Count the values that are outside the limits
count = 0
for value in units:
    if value < low or value > high:
        count = count + 1
print("Number of outliers:", count)

outliers = df_cleaned[(df_cleaned["Units_kWh"] < low) | (df_cleaned["Units_kWh"] > high)]
print(outliers[["Date", "Building", "Units_kWh"]])

# ==========================================
# Cell 15: Temperature vs consumption
# ==========================================
# Sample data (replace with real temperature readings when available)
temps = [10, 12, 18, 22, 25, 28, 32, 14, 20, 30]
sample_units = [5.2, 5.8, 4.1, 3.9, 4.5, 6.3, 7.1, 5.5, 4.0, 6.8]

groups = {"Cold": [], "Moderate": [], "Hot": []}

for temp, units_used in zip(temps, sample_units):
    if temp < 15:
        groups["Cold"].append(units_used)
    elif temp <= 25:
        groups["Moderate"].append(units_used)
    else:
        groups["Hot"].append(units_used)

averages = {}
for name, values in groups.items():
    if values:
        averages[name] = sum(values) / len(values)
        print(f"{name:<9} days : {len(values)} records | Average kWh: {round(averages[name], 2)}")
    else:
        print(f"{name:<9} days : 0 records")

if averages:
    print(f"\n{max(averages, key=averages.get)} days use the most energy.")

# ==========================================
# Cell 16: High / Normal label
# ==========================================
# Assumption: High = more than (mean + 1 standard deviation)
threshold = df_cleaned["Units_kWh"].mean() + df_cleaned["Units_kWh"].std()
print("Threshold (kWh):", round(threshold, 2))

labels = []
high_count = 0
normal_count = 0

for value in df_cleaned["Units_kWh"]:
    if value > threshold:
        labels.append("High")
        high_count = high_count + 1
    else:
        labels.append("Normal")
        normal_count = normal_count + 1

df_cleaned["Label"] = labels

print("High records:", high_count)
print("Normal records:", normal_count)

# ==========================================
# Cell 17: Estimated cost
# ==========================================
# Assumption: tariff is Rs 8 per kWh (not a real bill)
tariff = 8
df_cleaned["Cost_Rs"] = df_cleaned["Units_kWh"] * tariff

print("Total estimated cost (Rs):", round(df_cleaned["Cost_Rs"].sum(), 2))
print()
for b in buildings:
    cost = df_cleaned[df_cleaned["Building"] == b]["Cost_Rs"].sum()
    print(b, ": Rs", round(cost, 2))

# ==========================================
# Cell 18: Energy-saving recommendations
# ==========================================
print("\n" + "-" * 40)
print("Energy-Saving Recommendations:")
print("1. Do an energy audit of", ranking[0], "because it uses the most energy.")
print("2. Shift heavy usage from peak hours to off-peak hours.")
print("3. Replace old lights with LEDs and add occupancy sensors.")
print("4. Switch off AC, lights and equipment when buildings are empty.")
print("5. Check the outlier days to find faulty equipment or wastage.")

# ==========================================
# Cell 19: Save the cleaned data
# ==========================================
df_cleaned.to_csv("building_energy_consumption_cleaned.csv", index=False)
print("Cleaned data saved. Final rows:", len(df_cleaned))