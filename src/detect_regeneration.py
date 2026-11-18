import pandas as pd

data = pd.read_csv("../data/raw/metadata.csv")

processes = data[data["type"] == "discharge"]

batteries = processes["battery_id"]

capacities = processes["Capacity"]
capacities = capacities.replace("[]", float("nan"))
capacities = pd.to_numeric(capacities, errors="raise")

capacity_changes = [None]

regenerations = [None]

for i in range(1, len(capacities)):
    if pd.isna(capacities.iloc[i]) or pd.isna(capacities.iloc[i-1]):
        capacity_changes.append(None)
        regenerations.append(None)
        continue
    else:
        capacity_diff = capacities.iloc[i] - capacities.iloc[i-1]
        capacity_changes.append(capacity_diff)
        if (capacity_diff > 0):
            regenerations.append("Yes")
        else:
            regenerations.append("No")


cycles = range(1, len(processes)+1)

pr_data = pd.DataFrame({
    "Battery": batteries,
    "Cycle": cycles,
    "Capacity(Ah)": capacities,
    "ΔQ": capacity_changes,
    "Candidate regeneration": regenerations
})

pr_data.to_csv("../data/processed/regeneration_events.csv", index=False)



