
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# =====================================
# AIRWISE CONFIGURATION
# =====================================

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AirWise | Air Quality Intelligence",
    page_icon="🌿",
    layout="wide"
)

# =====================================
# CUSTOM DESIGN
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #f4f8f5;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #174c35;
}

.subtitle {
    color: #64776b;
    font-size: 15px;
}

.metric-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e2ece5;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

.metric-label {
    color: #66776d;
    font-size: 14px;
}

.metric-value {
    color: #174c35;
    font-size: 29px;
    font-weight: 800;
}

.section-title {
    color: #174c35;
    font-size: 23px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# HEADER
# =====================================

st.markdown(
    '<div class="main-title">🌿 AirWise</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Intelligent Air Quality Monitoring & Safe Activity Planner</div>',
    unsafe_allow_html=True
)

st.write("")

# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("🌍 Location Settings")

location_name = st.sidebar.text_input(
    "Location Name",
    value="Chennai"
)

latitude = st.sidebar.number_input(
    "Latitude",
    value=13.0827,
    format="%.4f"
)

longitude = st.sidebar.number_input(
    "Longitude",
    value=80.2707,
    format="%.4f"
)

fetch_button = st.sidebar.button(
    "🔄 Fetch Live AQI",
    use_container_width=True
)

# =====================================
# API FUNCTIONS
# =====================================

def fetch_live_data(lat, lon):

    response = requests.get(
        f"{API_URL}/air-quality",
        params={
            "latitude": lat,
            "longitude": lon
        },
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def fetch_history(lat, lon):

    response = requests.get(
        f"{API_URL}/history",
        params={
            "latitude": lat,
            "longitude": lon
        },
        timeout=30
    )

    response.raise_for_status()

    return response.json()


# =====================================
# FETCH DATA
# =====================================

if "live_data" not in st.session_state:
    st.session_state.live_data = None

if fetch_button:

    try:
        with st.spinner("Fetching live air quality data..."):

            st.session_state.live_data = fetch_live_data(
                latitude,
                longitude
            )

        st.sidebar.success("Data updated successfully!")

    except requests.exceptions.RequestException as error:
        st.error(f"Backend connection failed: {error}")


# =====================================
# DASHBOARD
# =====================================

if st.session_state.live_data:

    result = st.session_state.live_data

    current = result["air_quality"].get(
        "current", {}
    )

    aqi = current.get("us_aqi")
    pm25 = current.get("pm2_5")
    pm10 = current.get("pm10")
    co = current.get("carbon_monoxide")
    no2 = current.get("nitrogen_dioxide")
    ozone = current.get("ozone")

    st.markdown(
        f"### 📍 {location_name} – Air Quality Overview"
    )

    st.caption(
        f"Last reported data: {current.get('time', 'Unavailable')} | Index: US AQI"
    )

    # AQI STATUS

    if aqi is not None:

        if aqi <= 50:
            status = "Good"
        elif aqi <= 100:
            status = "Moderate"
        elif aqi <= 150:
            status = "Unhealthy for Sensitive Groups"
        elif aqi <= 200:
            status = "Unhealthy"
        elif aqi <= 300:
            status = "Very Unhealthy"
        else:
            status = "Hazardous"

    else:
        status = "Unavailable"

    st.info(f"Current US AQI Category: {status}")

    # METRIC CARDS

    def metric_card(label, value, unit):

        display_value = (
            f"{value} {unit}"
            if value is not None
            else "Unavailable"
        )

        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{display_value}</div>
        </div>
        """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card("US AQI", aqi, "")

    with col2:
        metric_card("PM2.5", pm25, "µg/m³")

    with col3:
        metric_card("PM10", pm10, "µg/m³")

    col4, col5, col6 = st.columns(3)

    with col4:
        metric_card("Carbon Monoxide", co, "µg/m³")

    with col5:
        metric_card("Nitrogen Dioxide", no2, "µg/m³")

    with col6:
        metric_card("Ozone", ozone, "µg/m³")

    st.write("")

    # =================================
    # LOCATION MAP
    # =================================

    st.markdown(
        '<div class="section-title">📍 Monitoring Location</div>',
        unsafe_allow_html=True
    )

    map_data = pd.DataFrame({
        "latitude": [latitude],
        "longitude": [longitude]
    })

    st.map(map_data, zoom=10)

    st.caption(
        f"{location_name} | {latitude}, {longitude}"
    )

    # =================================
    # HISTORICAL DATA
    # =================================

    st.markdown(
        '<div class="section-title">📊 Historical AQI Analysis</div>',
        unsafe_allow_html=True
    )

    try:

        history_result = fetch_history(
            latitude,
            longitude
        )

        records = history_result.get(
            "history", []
        )

        if records:

            df = pd.DataFrame(records)

            df["recorded_at"] = pd.to_datetime(
                df["recorded_at"]
            )

            df = df.sort_values("recorded_at")

            if df["us_aqi"].notna().any():

                fig = px.line(
                    df,
                    x="recorded_at",
                    y="us_aqi",
                    markers=True,
                    title="US AQI History",
                    labels={
                        "recorded_at": "Recorded Time",
                        "us_aqi": "US AQI"
                    }
                )

                fig.update_layout(
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    font_color="#174c35"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.warning("AQI history values are unavailable.")

            st.markdown("#### Recent Records")

            st.dataframe(
                df.sort_values(
                    "recorded_at",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No historical records available.")

    except requests.exceptions.RequestException as error:

        st.warning(f"History unavailable: {error}")

else:

    st.info(
        "👈 Select your location and click Fetch Live AQI to view the dashboard."
    )

    st.markdown("""
    ### Welcome to AirWise

    Monitor air quality, compare pollution indicators
    and explore historical environmental data.
    """)

# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "AirWise | Intelligent Environmental Monitoring System | Data powered by Open-Meteo"
)
