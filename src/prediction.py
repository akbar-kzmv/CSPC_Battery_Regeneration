import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

data = pd.read_csv("../data/processed/rest_analysis.csv")

#Discharge processes
discharge_processes = data[data["Type"] == "discharge"].copy()

#Capacity
discharge_processes["Capacity(Ah)"] = pd.to_numeric(discharge_processes["Capacity(Ah)"])

#Copying non-zero values (they might indicate experimental error)
discharge_processes = discharge_processes[discharge_processes["Capacity(Ah)"] > 0].copy()

#Rest durations
discharge_processes["Rest time"] = pd.to_numeric(discharge_processes["Rest time"].str.replace(" min", ""))

#Sorting the processes
discharge_processes["Next test start"] = pd.to_datetime(discharge_processes["Next test start"])

discharge_processes = discharge_processes.sort_values(["Battery", "Next test start"])

#Previous discharge capacity
discharge_processes["Previous capacity"] = discharge_processes.groupby("Battery")["Capacity(Ah)"].shift(1)

#Removing missing values
prediction_data = discharge_processes.dropna(subset=["Capacity(Ah)", "Previous capacity", "Rest time"]).copy()

print("Number of valid observations:", len(prediction_data))

#Training and testing data
train_parts = []
test_parts = []

for battery, battery_data in prediction_data.groupby("Battery"):
    split = int(len(battery_data) * 0.8)

    train_parts.append(battery_data.iloc[:split])
    test_parts.append(battery_data.iloc[split:])

train_data = pd.concat(train_parts)
test_data = pd.concat(test_parts)

print("Training observations:", len(train_data))
print("Testing observations:", len(test_data))

#Target (what we want to predict)
y_train = train_data["Capacity(Ah)"]
y_test = test_data["Capacity(Ah)"]

#Model 1 - Without rest duration
X_train = train_data[["Previous capacity"]]
X_test = test_data[["Previous capacity"]]

model1 = LinearRegression()
model1.fit(X_train, y_train)

prediction1 = model1.predict(X_test)

#Model 2 - With rest duration
X_train_rest = train_data[["Previous capacity", "Rest time"]]
X_test_rest = test_data[["Previous capacity", "Rest time"]]

model2 = LinearRegression()
model2.fit(X_train_rest, y_train)

prediction2 = model2.predict(X_test_rest)

#Model 1 - statistics
mse1 = mean_squared_error(y_test, prediction1)
rmse1 = mse1 ** 0.5
mae1 = mean_absolute_error(y_test, prediction1)
r2_1 = r2_score(y_test, prediction1)

#Model 2 - statistics
mse2 = mean_squared_error(y_test, prediction2)
rmse2 = mse2 ** 0.5
mae2 = mean_absolute_error(y_test, prediction2)
r2_2 = r2_score(y_test, prediction2)

print("\nModel 1 - Without rest duration:")
print(f"MSE: {mse1:.6f}")
print(f"RMSE: {rmse1:.6f}")
print(f"MAE: {mae1:.6f}")
print(f"R2: {r2_1:.6f}")

print("\nModel 2 - With rest duration:")
print(f"MSE: {mse2:.6f}")
print(f"RMSE: {rmse2:.6f}")
print(f"MAE: {mae2:.6f}")
print(f"R2: {r2_2:.6f}")

#Comparing the results
print("\nComparing the results:")
print(f"MSE difference: {mse1 - mse2:.6f}")
print(f"RMSE difference: {rmse1 - rmse2:.6f}")
print(f"MAE difference: {mae1 - mae2:.6f}")
print(f"R2 difference: {r2_2 - r2_1:.6f}")

if mse2 < mse1:
    print("Rest duration improved the prediction.")
elif mse2 > mse1:
    print("Rest duration did not improve the prediction.")
else:
    print("Both models have the same MSE.")