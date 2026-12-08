import pandas as pd
import matplotlib.pyplot as plt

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
