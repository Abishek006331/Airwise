
import pandas as pd
import joblib
import os

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

# =====================================
# AIRWISE - MULTI CITY ML MODEL
# =====================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATA_PATH = os.path.join(
    BASE_DIR, "data", "city_air_quality.csv"
)

MODEL_PATH = os.path.join(
    BASE_DIR, "ml", "city_aqi_model.pkl"
)

# Load dataset
df = pd.read_csv(DATA_PATH)

# Convert city names into numeric columns
df = pd.get_dummies(df, columns=["city"])

# Input features
feature_columns = [
    "pm2_5",
    "pm10",
    "carbon_monoxide",
    "nitrogen_dioxide",
    "ozone"
] + [col for col in df.columns if col.startswith("city_")]

X = df[feature_columns]
y = df["us_aqi"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.33,
    random_state=42
)

# Train model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Evaluate
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)

# Save model and feature columns
joblib.dump(
    {
        "model": model,
        "features": feature_columns
    },
    MODEL_PATH
)

print("AirWise Multi-City Model Training Completed!")
print("Mean Absolute Error:", round(mae, 2))
print("Model saved:", MODEL_PATH)
