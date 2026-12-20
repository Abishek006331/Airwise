
import joblib
import pandas as pd
import os

# Model file path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "aqi_model.pkl")

# Load trained model
model = joblib.load(MODEL_PATH)


def predict_aqi(
    pm2_5,
    pm10,
    carbon_monoxide,
    nitrogen_dioxide,
    ozone
):

    input_data = pd.DataFrame([{
        "pm2_5": pm2_5,
        "pm10": pm10,
        "carbon_monoxide": carbon_monoxide,
        "nitrogen_dioxide": nitrogen_dioxide,
        "ozone": ozone
    }])

    prediction = model.predict(input_data)

    return round(float(prediction[0]), 2)


# Test prediction
if __name__ == "__main__":

    result = predict_aqi(
        pm2_5=35,
        pm10=50,
        carbon_monoxide=220,
        nitrogen_dioxide=10,
        ozone=75
    )

    print("===== AIRWISE AQI PREDICTION =====")
    print("Predicted US AQI:", result)
