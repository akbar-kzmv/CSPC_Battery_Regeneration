import pandas as pd

data = pd.read_csv("../data/processed/processed_metadata.csv")

#Batteries
batteries = data["Battery"]

#Processes
processes = data["Type"]

#Previous process end
process_end = data.groupby("Battery")["End"].shift(1)

#Next process start
next_process_start = data["Start"]

#Rest times
rest_times = pd.to_datetime(next_process_start) - pd.to_datetime(process_end)
rest_minutes = rest_times.dt.total_seconds() / 60 #Converting seconds to minutes for displaying
formatted_minutes = []

for value in rest_minutes:
    if not pd.isna(value):
        formatted_minutes.append(f"{value:g} min")
    else:
        formatted_minutes.append("")

#Discharge processes
discharge_processes = data[data["Type"] == "discharge"] #To obtain the first value of capacity

#Capacity
capacities = data["Capacity"]
capacities = capacities.replace("[]", float("nan"))
capacities = pd.to_numeric(capacities, errors="raise") #Raise error if values cannot be converted to float

#Capacity changes
capacity_changes = []

#Regeneration
regenerations = []

prev_capacity = None #Stores the value of previous capacity
prev_battery = None #Stores the value of previous battery (to prevent mixing from different experiments)

for i in range(len(capacities)):
    if pd.isna(capacities.iloc[i]) or capacities.iloc[i] == 0:
        capacity_changes.append(None)
        regenerations.append(None)

    elif batteries.iloc[i] != prev_battery or pd.isna(prev_capacity):
        capacity_changes.append(None)
        regenerations.append(None)

        prev_capacity = capacities.iloc[i]
        prev_battery = batteries.iloc[i]

    else:
        capacity_diff = capacities.iloc[i] - prev_capacity
        prev_capacity = capacities.iloc[i]

        capacity_changes.append(capacity_diff)

        if capacity_diff > 0:
            regenerations.append("Yes")
        else:
            regenerations.append("No")

pr_data = pd.DataFrame({
    "Battery": batteries,
    "Type": processes,
    "Previous test end": process_end,
    "Next test start": next_process_start,
    "Rest time": formatted_minutes,
    "Capacity(Ah)": capacities,
    "ΔQ": capacity_changes,
    "Regeneration": regenerations
})

pr_data.to_csv("../data/processed/rest_analysis.csv", index=False)
