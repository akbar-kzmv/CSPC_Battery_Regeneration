
import pandas as pd
import pytest

data = pd.read_csv("data/processed/rest_analysis.csv")


#TEST 1
def test_previous_capacity():
    #Check whether previous capacities are calculated separately for each battery
    test_data = pd.DataFrame({
        "Battery": ["B0005", "B0005", "B0005", "B0006", "B0006"],
        "Capacity(Ah)": [1.6, 1.5, 1.4, 1.8, 1.7]
    })

    previous = test_data.groupby("Battery")["Capacity(Ah)"].shift(1)

    assert pd.isna(previous.iloc[0])
    assert previous.iloc[1] == pytest.approx(1.6)
    assert previous.iloc[2] == pytest.approx(1.5)

    assert pd.isna(previous.iloc[3])
    assert previous.iloc[4] == pytest.approx(1.8)


#TEST 2
def test_valid_capacities():
    #Check whether zero and missing capacity values are excluded
    discharge = data[data["Type"] == "discharge"].copy()

    discharge = discharge[discharge["Capacity(Ah)"] > 0]

    assert (discharge["Capacity(Ah)"] > 0).all()
    assert discharge["Capacity(Ah)"].notna().all()
    assert (discharge["Type"] == "discharge").all()


#TEST 3
def test_train_test_split():
    #Check whether the first 80% of observations are used for training
    test_data = pd.DataFrame({
        "Battery": ["B0005"] * 5 + ["B0006"] * 5,
        "Capacity(Ah)": [1.6, 1.5, 1.4, 1.3, 1.2,
                         1.8, 1.7, 1.6, 1.5, 1.4]
    })

    train_parts = []
    test_parts = []

    for battery, battery_data in test_data.groupby("Battery"):
        split = int(len(battery_data) * 0.8)

        train_parts.append(battery_data.iloc[:split])
        test_parts.append(battery_data.iloc[split:])

    train_data = pd.concat(train_parts)
    test_data_result = pd.concat(test_parts)

    assert len(train_data) == 8
    assert len(test_data_result) == 2

    assert train_data["Capacity(Ah)"].tolist() == [
        1.6, 1.5, 1.4, 1.3, 1.8, 1.7, 1.6, 1.5
    ]

    assert test_data_result["Capacity(Ah)"].tolist() == [1.2, 1.4]


#TEST 4
def test_model_features():
    #Check whether both models use the correct input features
    prediction_data = data[data["Type"] == "discharge"].copy()
    prediction_data = prediction_data[prediction_data["Capacity(Ah)"] > 0]

    prediction_data["Rest time"] = pd.to_numeric(
        prediction_data["Rest time"].str.replace(" min", "")
    )

    prediction_data["Previous capacity"] = prediction_data.groupby("Battery")["Capacity(Ah)"].shift(1)

    prediction_data = prediction_data.dropna(
        subset=["Capacity(Ah)", "Previous capacity", "Rest time"]
    )

    X_model1 = prediction_data[["Previous capacity"]]
    X_model2 = prediction_data[["Previous capacity", "Rest time"]]

    assert X_model1.columns.tolist() == ["Previous capacity"]
    assert X_model2.columns.tolist() == ["Previous capacity", "Rest time"]

    assert X_model1["Previous capacity"].notna().all()
    
    assert X_model2["Previous capacity"].notna().all()
    assert X_model2["Rest time"].notna().all()
