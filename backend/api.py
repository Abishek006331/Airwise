
from fastapi import APIRouter, HTTPException
from backend.data_service import get_air_quality
from backend.database import (
    save_air_quality,
    get_air_quality_history
)
from ml.predict import predict_aqi
from ml.predict_city import predict_city_aqi
router = APIRouter()


@router.get("/")
def home():
    return {
        "message": "Welcome to AirWise API",
        "status": "Running"
    }


@router.get("/air-quality")
def air_quality(
    latitude: float = 13.0827,
    longitude: float = 80.2707
):

    result = get_air_quality(latitude, longitude)

    if result is None:
        raise HTTPException(
            status_code=503,
            detail="Unable to fetch air quality data"
        )

    record_id = save_air_quality(
        latitude,
        longitude,
        result
    )

    return {
        "message": "Air quality data fetched and saved",
        "record_id": record_id,
        "location": {
            "latitude": latitude,
            "longitude": longitude
        },
        "air_quality": result
    }


@router.get("/history")
def history(
    latitude: float = 13.0827,
    longitude: float = 80.2707
):

    records = get_air_quality_history(
        latitude,
        longitude
    )

    return {
        "total_records": len(records),
        "history": records
    }

# ==========================================
# LOCATION COMPARISON API
# ==========================================

@router.get("/compare")
def compare_locations():

    locations = [
        {
            "name": "Chennai",
            "latitude": 13.0827,
            "longitude": 80.2707
        },
        {
            "name": "Bangalore",
            "latitude": 12.9716,
            "longitude": 77.5946
        },
        {
            "name": "Coimbatore",
            "latitude": 11.0168,
            "longitude": 76.9558
        }
    ]

    comparison = []

    for place in locations:

        result = get_air_quality(
            place["latitude"],
            place["longitude"]
        )

        if result and result.get("current"):

            current = result["current"]

            comparison.append({
                "location": place["name"],
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "us_aqi": current.get("us_aqi"),
                "pm2_5": current.get("pm2_5"),
                "pm10": current.get("pm10")
            })

    return {
        "total_locations": len(comparison),
        "comparison": comparison
    }

# ==========================================
# AIRWISE - AQI PREDICTION API
# ==========================================

@router.get("/predict")
def predict_air_quality(
    pm2_5: float,
    pm10: float,
    carbon_monoxide: float,
    nitrogen_dioxide: float,
    ozone: float
):

    prediction = predict_aqi(
        pm2_5,
        pm10,
        carbon_monoxide,
        nitrogen_dioxide,
        ozone
    )

    return {
        "message": "AQI prediction completed",
        "predicted_us_aqi": prediction,
        "model_type": "Random Forest Regressor",
        "note": "Demo estimate based on sample training data"
    }
# ==========================================
# AIRWISE - MULTI CITY AQI PREDICTION
# ==========================================

@router.get("/predict-city")
def predict_city(
    city: str,
    pm2_5: float,
    pm10: float,
    carbon_monoxide: float,
    nitrogen_dioxide: float,
    ozone: float
):

    supported_cities = [
        "Chennai",
        "Bangalore",
        "Coimbatore"
    ]

    if city.title() not in supported_cities:
        raise HTTPException(
            status_code=400,
            detail="Unsupported city"
        )

    prediction = predict_city_aqi(
        city,
        pm2_5,
        pm10,
        carbon_monoxide,
        nitrogen_dioxide,
        ozone
    )

    return {
        "city": city.title(),
        "predicted_us_aqi": prediction,
        "model": "Multi-City Random Forest",
        "note": "Demo estimate using synthetic sample data"
    }