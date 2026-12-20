
import requests

# AirWise - Air Quality Data Service

def get_air_quality(latitude, longitude):

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "pm10",
            "pm2_5",
            "carbon_monoxide",
            "nitrogen_dioxide",
            "ozone",
            "us_aqi"
        ],
        "timezone": "auto"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        return data

    except requests.exceptions.RequestException as error:
        print("API Error:", error)
        return None


# Chennai location
if __name__ == "__main__":

    result = get_air_quality(
        latitude=13.0827,
        longitude=80.2707
    )

    if result:
        print("\n===== AIRWISE LIVE AIR QUALITY =====")

        current = result.get("current", {})

        for key, value in current.items():
            print(f"{key}: {value}")

    else:
        print("Unable to fetch air quality data.")

