import pandas as pd
import pytest
from src.preprocess import calculate_end_times, convert_to_time, select_csv

data = pd.read_csv("data/raw/metadata.csv")
pr_data = pd.read_csv("data/processed/processed_metadata.csv")

#TEST 1
def test_end_times():
    start_time = [convert_to_time("2010. 7. 21. 15. 0. 35.093")]
    duration = [6436.141]

    result = calculate_end_times(start_time, duration)

    expected = convert_to_time("2010. 07. 21. 16. 47. 51.234")

    assert result[0] == expected

#TEST 2
def test_csv():
    #We check first 3 iterations to see if it works correctly for all three processes
    test_durations = []
    expected_durations = [6436.141, None, 10803.313]
    for i in range(3):
        select_csv(data, test_durations, i)

    assert test_durations == expected_durations

#TEST 3
def test_capacities():
    #We check whether the capacities are processed correctly
    capacity_raw = data["Capacity"].to_list()
    capacity_processed = pr_data["Capacity"].to_list()
    
    assert capacity_raw == capacity_processed

#TEST 4
def test_battery_ids():
    #We check whether the battery ids match in Orinigal dataset and Processed dataset (order, processes, etc)
    battery_id_raw = data["battery_id"].to_list()
    battery_id_processed = pr_data["Battery"].to_list()

    assert battery_id_raw == battery_id_processed

#TEST 5
def test_process_types():
    #Same as TEST 4 - but we check process types (not battery ids)
    process_raw = data["type"].to_list()
    process_processed = pr_data["Type"].to_list()

    assert process_raw == process_processed

#TEST 6
def test_files():
    files_raw = data["filename"].to_list()
    files_processed = pr_data["Filename"].to_list()
    
    assert files_raw == files_processed

