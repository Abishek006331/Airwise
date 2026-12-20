
import joblib
import pandas as pd
import os

# Model path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "city_aqi_model.pkl"
)

# Load model
saved_data = joblib.load(MODEL_PATH)

model = saved_data["model"]
feature_columns = saved_data["features"]


def predict_city_aqi(
    city,
    pm2_5,
    pm10,
    carbon_monoxide,
    nitrogen_dioxide,
    ozone
):

    city = city.strip().title()

    input_data = {
        "pm2_5": pm2_5,
        "pm10": pm10,
        "carbon_monoxide": carbon_monoxide,
        "nitrogen_dioxide": nitrogen_dioxide,
        "ozone": ozone
    }

    # Add city information
    for feature in feature_columns:

        if feature.startswith("city_"):

            input_data[feature] = (
                1 if feature == f"city_{city}" else 0
            )

    # Arrange columns
    df = pd.DataFrame(
        [input_data],
        columns=feature_columns
    )

    prediction = model.predict(df)

    return round(float(prediction[0]), 2)


# Test prediction
if __name__ == "__main__":

    result = predict_city_aqi(
        city="Chennai",
        pm2_5=35,
        pm10=50,
        carbon_monoxide=220,
        nitrogen_dioxide=10,
        ozone=75
    )

    print("AirWise Multi-City Prediction")
    print("Predicted US AQI:", result)
