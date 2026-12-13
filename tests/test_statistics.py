
import pandas as pd
import pytest

data = pd.read_csv("data/processed/rest_analysis.csv")


#TEST 1
def test_regeneration_percentage():
    #Check whether regeneration percentage is correct
    valid_changes = data["ΔQ"].dropna()
    positive_changes = (valid_changes > 0).sum()

    percentage = positive_changes * 100 / len(valid_changes)

    expected = (data["Regeneration"] == "Yes").sum() * 100 / data["ΔQ"].count()

    assert percentage == pytest.approx(expected)
    assert 0 <= percentage <= 100


#TEST 2
def test_positive_capacity_changes():
    #Check whether only positive capacity changes are selected
    positive_changes = data[data["ΔQ"] > 0]["ΔQ"]

    assert (positive_changes > 0).all()
    assert len(positive_changes) == (data["Regeneration"] == "Yes").sum()

    assert positive_changes.min() > 0
    assert positive_changes.mean() >= positive_changes.min()
    assert positive_changes.mean() <= positive_changes.max()


#TEST 3
def test_rest_durations():
    #Check whether rest durations are converted correctly to minutes
    rest_minutes = pd.to_numeric(
        data["Rest time"].str.replace(" min", "")
    )

    assert rest_minutes.count() == data["Rest time"].count()
    assert (rest_minutes.dropna() >= 0).all()

    assert rest_minutes.quantile(0.25) <= rest_minutes.median()
    assert rest_minutes.median() <= rest_minutes.quantile(0.75)


#TEST 4
def test_regeneration_groups():
    #Check whether regeneration and non-regeneration groups are separated correctly
    regeneration = data[data["ΔQ"] > 0]
    nonregeneration = data[data["ΔQ"] <= 0]

    assert (regeneration["ΔQ"] > 0).all()
    assert (nonregeneration["ΔQ"] <= 0).all()

    assert len(regeneration) + len(nonregeneration) == data["ΔQ"].count()


#TEST 5
def test_regeneration_rate_intervals():
    #Check calculation of regeneration rates for known example values
    rest = [1.2, 1.3, 1.7, 1.8, 6.0, 12.0]
    changes = [0.1, -0.1, 0.2, 0.3, -0.2, 0.1]

    intervals = [1, 1.5, 2, 5, 10, float("inf")]

    groups = pd.cut(rest, bins=intervals)
    regeneration = pd.Series(changes) > 0

    rates = regeneration.groupby(groups, observed=True).mean() * 100

    assert rates.iloc[0] == pytest.approx(50)
    assert rates.iloc[1] == pytest.approx(100)
    assert rates.iloc[2] == pytest.approx(0)
    assert rates.iloc[3] == pytest.approx(100)


#TEST 6
def test_battery_regeneration_rate():
    #Check whether regeneration rates are calculated separately for each battery
    battery_data = data[data["Type"] == "discharge"].dropna(subset=["ΔQ"]).copy()

    battery_data["Regeneration"] = battery_data["ΔQ"] > 0

    rates = battery_data.groupby("Battery")["Regeneration"].mean() * 100

    for battery, battery_group in battery_data.groupby("Battery"):
        positive = (battery_group["ΔQ"] > 0).sum()
        expected = positive * 100 / len(battery_group)

        assert rates[battery] == pytest.approx(expected)
        assert 0 <= rates[battery] <= 100
