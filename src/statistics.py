import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu

#Statistics
data = pd.read_csv("../data/processed/rest_analysis.csv")

discharge_num = len(data[data["Type"] == "discharge"])

capacities_num = data["Capacity(Ah)"].count()

capacity_change_num = capacities_num - 1

positive_regeneration_num = (data["Regeneration"] == "Yes").sum()

regeneration_percentage = (positive_regeneration_num * 100) / capacity_change_num 

rest_durations_num = len(data["Rest time"])
valid_rest_num = data["Rest time"].count()
missing_rest_num = rest_durations_num - valid_rest_num

#Capacity regeneration analysis
#Positive changes
positive_capacity_change = data[data["ΔQ"] > 0] #Positive Capacity Change (PCC)
capacity_change = data["ΔQ"].dropna() #Drop missing values

print("Analysis of positive capacity changes: ")
pcc_mean = positive_capacity_change["ΔQ"].mean() #Average positive capacity increase
print(f"Average positive capacity increase: {pcc_mean:.6f}")
pcc_median = positive_capacity_change["ΔQ"].median() #Middle value of all capacity increases
print(f"Middle value of all capacity increases: {pcc_median:.6f}")
pcc_max = positive_capacity_change["ΔQ"].max() #The largest capacity increase
print(f"The largest capacity increase: {pcc_max:.6f}")
pcc_min = positive_capacity_change["ΔQ"].min() #The smallest capacity increase
print(f"The smallest capacity increase: {pcc_min:.6f}")
pcc_std = positive_capacity_change["ΔQ"].std() #Variability of capacity increase (how are they spread)
print(f"Variability of capacity increase (how are they spread): {pcc_std:.6f}")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].hist(positive_capacity_change["ΔQ"], bins=20)
axes[0].set_title("Full range")
axes[0].set_xlabel("Positive capacity increase (Ah)")
axes[0].set_ylabel("Number of events")

axes[1].hist(positive_capacity_change["ΔQ"], bins=20, range=(0, 0.05))
axes[1].set_title("Zoom -> 0–0.05 Ah")
axes[1].set_xlabel("Positive capacity increase (Ah)")
axes[1].set_ylabel("Number of events")

plt.tight_layout()
plt.savefig("../results/figures/positive_capacity_changes_histogram.png")
plt.show()

#All changes
fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].hist(capacity_change, bins=20)
axes[0].set_title("Full range")
axes[0].set_xlabel("All capacity increase (Ah)")
axes[0].set_ylabel("Number of events")

axes[1].hist(capacity_change, bins=20, range=(-0.05, 0.05))
axes[1].set_title("Zoom -> -0.05–0.05 Ah")
axes[1].set_xlabel("All capacity increase (Ah)")
axes[1].set_ylabel("Number of events")

plt.tight_layout()
plt.savefig("../results/figures/all_capacity_changes_histogram.png")
plt.show()

#Rest durations analysis
rest_minutes = pd.to_numeric(
    data["Rest time"].str.replace(" min", "", regex=False),
    errors="raise"
) #Converting back to float numbers

rest_minutes = rest_minutes.dropna() #Rest Minutes (RM)

print("\nAnalysis of rest durations (in min): ")
rm_mean = rest_minutes.mean() #Average positive capacity increase
print(f"Average rest duration time: {rm_mean:.6f}")
rm_median = rest_minutes.median() #Middle value of all capacity increases
print(f"Middle value of all rest durations: {rm_median:.6f}")
rm_max = rest_minutes.max() #The largest capacity increase
print(f"The largest rest duration: {rm_max:.6f}")
rm_min = rest_minutes.min() #The smallest capacity increase
print(f"The smallest rest duration: {rm_min:.6f}")
rm_std = rest_minutes.std() #Variability of capacity increase (how are they spread)
print(f"Variability of rest durations (how are they spread): {rm_std:.6f}")
rm_qnt = rest_minutes.quantile() #50% of middle observations
print(f"50% of middle observations: {rm_qnt:.6f}")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].hist(rest_minutes, bins=20)
axes[0].set_xlabel("Rest time (min)")
axes[0].set_ylabel("Number of observations")
axes[0].set_title("Distribution of rest durations")

axes[1].hist(rest_minutes, bins=30, range=(1, 2))
axes[1].set_title("Zoom -> 1 - 2 min")
axes[1].set_xlabel("Rest time (min)")
axes[1].set_ylabel("Number of observations")


plt.tight_layout()
plt.savefig("../results/figures/rest_times_histogram.png")
plt.show()

#Relationship between Rest Durations and Capacity Regenerations
discharge_processes = data[data["Type"] == "discharge"]

discharge_rest_minutes = pd.to_numeric(
    discharge_processes["Rest time"].str.replace(" min", "", regex=False),
    errors="raise"
)

rest_minutes_cleaned = []
capacity_changes_cleaned = []

for i in range(len(discharge_rest_minutes)):
    rest = discharge_rest_minutes.iloc[i]
    change = discharge_processes["ΔQ"].iloc[i]

    if not pd.isna(rest) and not pd.isna(change):
        rest_minutes_cleaned.append(rest)
        capacity_changes_cleaned.append(change)

plt.figure(figsize=(10, 6))
plt.scatter(rest_minutes_cleaned, capacity_changes_cleaned)

plt.xlabel("Rest duration (min)")
plt.ylabel("Capacity change ΔQ (Ah)")
plt.title("Rest Duration vs Capacity Change")

plt.grid(True)
plt.tight_layout()
plt.savefig("../results/figures/rest_vs_capacity.png")
plt.show()


regeneration_rest = data[data["ΔQ"] > 0]["Rest time"]
regeneration_rest = pd.to_numeric(
    regeneration_rest.str.replace(" min", "", regex=False),
    errors="raise"
)

nonregeneration_rest = data[data["ΔQ"] <= 0]["Rest time"]
nonregeneration_rest = pd.to_numeric(
    nonregeneration_rest.str.replace(" min", "", regex=False),
    errors="raise"
)

print("-----")
print("Regeneration mean:", regeneration_rest.mean())
print("Regeneration median:", regeneration_rest.median())

print("Non-regeneration mean:", nonregeneration_rest.mean())
print("Non-regeneration median:", nonregeneration_rest.median())

#Creating boxplot from rest duration values
plt.figure(figsize=(8, 5))

plt.boxplot([regeneration_rest.dropna(), nonregeneration_rest.dropna()],
            tick_labels=["Regeneration", "Non-regeneration"],
            showfliers=False)


plt.ylabel("Rest duration (min)")
plt.title("Rest Duration by Regeneration Status")

plt.grid(True)
plt.tight_layout()
plt.savefig("../results/figures/rest_comparison.png")
plt.show()

#Mann-Whithey U Test

#H0 - Regeneration and Non-regeneration have the same rest duration distribution (No effect)
#H1 - Distributions differ (there is effect)
print("-----")
print("Mann-Whitney U Test: ")
statistic, p_value = mannwhitneyu(
    regeneration_rest.dropna(),
    nonregeneration_rest.dropna(),
    alternative="two-sided"
)

print("p-value:", p_value)
print("Conclusion: p-value is less than 0.05 -> so we reject H0, meaning that regeneration events HAVE effect to rest durations")