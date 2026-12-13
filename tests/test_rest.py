
import pandas as pd
import pytest

data = pd.read_csv("data/processed/processed_metadata.csv")
rest_data = pd.read_csv("data/processed/rest_analysis.csv")


#TEST 1
def test_battery_ids():
    #Check whether the battery IDs are preserved
    battery_ids = data["Battery"].to_list()
    battery_ids_rest = rest_data["Battery"].to_list()

    assert battery_ids == battery_ids_rest


#TEST 2
def test_process_types():
    #Check whether the process types are preserved
    processes = data["Type"].to_list()
    processes_rest = rest_data["Type"].to_list()

    assert processes == processes_rest


#TEST 3
def test_rest_times():
    #Check whether rest durations are calculated correctly
    previous_end = data.groupby("Battery")["End"].shift(1)
    next_start = data["Start"]

    expected_rest = (pd.to_datetime(next_start) - pd.to_datetime(previous_end)).dt.total_seconds() / 60

    actual_rest = pd.to_numeric(rest_data["Rest time"].str.replace(" min", ""))

    for i in range(len(expected_rest)):
        if pd.isna(expected_rest.iloc[i]):
            assert pd.isna(actual_rest.iloc[i])
        else:
            assert actual_rest.iloc[i] == pytest.approx(expected_rest.iloc[i], rel=1e-5)


#TEST 4
def test_capacity_changes():
    #Checks capacity changes are calculated correctly
    for battery, battery_data in rest_data.groupby("Battery"):
        valid_data = battery_data[
            (battery_data["Capacity(Ah)"] > 0)
        ]

        capacities = valid_data["Capacity(Ah)"].to_list()
        changes = valid_data["ΔQ"].to_list()

        assert pd.isna(changes[0])

        for i in range(1, len(capacities)):
            expected = capacities[i] - capacities[i - 1]
            assert changes[i] == pytest.approx(expected)


#TEST 5
def test_regeneration():
    #Check whether positive capacity changes are labeled correctly
    for i in range(len(rest_data)):
        capacity_diff = rest_data["ΔQ"].iloc[i]
        regeneration = rest_data["Regeneration"].iloc[i]

        if pd.isna(capacity_diff):
            assert pd.isna(regeneration)
        elif capacity_diff > 0:
            assert regeneration == "Yes"
        else:
            assert regeneration == "No"


#TEST 6
def test_zero_capacities():
    #Check that zero capacities are excluded from capacity change calculations
    zero_capacities = rest_data[rest_data["Capacity(Ah)"] == 0]

    assert zero_capacities["ΔQ"].isna().all()
    assert zero_capacities["Regeneration"].isna().all()
