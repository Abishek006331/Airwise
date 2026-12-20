
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
import joblib
import os

# ==================================
# AIRWISE - AQI MACHINE LEARNING
# ==================================

# Project folder path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "air_quality_data.csv"
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "aqi_model.pkl"
)

# Load dataset
df = pd.read_csv(DATA_PATH)

# Input features
X = df[
    [
        "pm2_5",
        "pm10",
        "carbon_monoxide",
        "nitrogen_dioxide",
        "ozone"
    ]
]

# Target value
y = df["us_aqi"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Create model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

# Train model
model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

mae = mean_absolute_error(
    y_test,
    predictions
)

# Save model
joblib.dump(model, MODEL_PATH)

print("AirWise ML Model Training Completed!")
print("Mean Absolute Error:", round(mae, 2))
print("Model saved at:", MODEL_PATH)
