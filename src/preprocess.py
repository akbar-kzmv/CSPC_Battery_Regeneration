import pandas as pd

#PART I: Functions
def convert_to_time(date):
    parts = date.strip("[]").split()
#2026. 5. 6. 16.   45.
    time = pd.Timestamp(
        year = int(float(parts[0])),
        month = int(float(parts[1])),
        day = int(float(parts[2])),
        hour = int(float(parts[3])),
        minute = int(float(parts[4]))
    ) + pd.to_timedelta(float(parts[5]), unit="s")

    return time

def calculate_end_times(start_times, duration):
    return pd.DatetimeIndex(start_times) + pd.to_timedelta(duration, unit="s")

def select_csv(data, duration, i):
    filename = data["filename"].iloc[i]
    test_data = pd.read_csv(f"data/raw/data/{filename}")
    
    if (data["type"].iloc[i] != "impedance"):
        duration.append(test_data["Time"].iloc[-1])
    else:
        duration.append(None)

#PART II: Working with data
if __name__ == "__main__": #Added to execute this code ONLY IF THE FILE IS RUN directly.
    data = pd.read_csv("data/raw/metadata.csv")

    #Battery ids
    batteries = data["battery_id"]

    #Process types
    types = data["type"]

    dates = data["start_time"]

    #Calculating Start times
    start_times = []

    for date in dates:
        time = convert_to_time(date)

        start_times.append(time)

    #Capacities
    capacities = data["Capacity"]

    #Calculating End times
    duration = []

    for i in range(len(data["filename"])):
        select_csv(data, duration, i)

    end_times = calculate_end_times(start_times, duration)

    #Filename
    filenames = data["filename"]

    #Creating new processed CSV file
    pr_data = pd.DataFrame({
        "Battery": batteries,
        "Type": types,
        "Start": start_times,
        "End": end_times,
        "Capacity": capacities,
        "Filename": filenames
    })

    pr_data.to_csv("data/processed/processed_metadata.csv", index=False)