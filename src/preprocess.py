import pandas as pd

data = pd.read_csv("../data/raw/metadata.csv")

#Battery ids
batteries = data["battery_id"]

#Process types
types = data["type"]

dates = data["start_time"]

#Calculating Start times
start_times = []

for date in dates:
    parts = date.strip("[]").split()

    time = pd.Timestamp(
        year = int(float(parts[0])),
        month = int(float(parts[1])),
        day = int(float(parts[2])),
        hour = int(float(parts[3])),
        minute = int(float(parts[4]))
    ) + pd.to_timedelta(float(parts[5]), unit="s")

    start_times.append(time)

#Capacities
capacities = data["Capacity"]

#Calculating End times
duration = []

for i in range(len(data["filename"])):
    filename = data["filename"].iloc[i]
    test_data = pd.read_csv(f"../data/raw/data/{filename}")

    if (data["type"].iloc[i] != "impedance"):
        duration.append(test_data["Time"].iloc[-1])
    else:
        duration.append(None)

end_times = pd.DatetimeIndex(start_times) + pd.to_timedelta(duration, unit="s")

#Creating new processed CSV file
pr_data = pd.DataFrame({
    "Battery": batteries,
    "Type": types,
    "Start": start_times,
    "End": end_times,
    "Capacity": capacities
})

pr_data.to_csv("../data/processed/processed_metadata.csv", index=False)