
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ==========================================
# AIRWISE CONFIGURATION
# ==========================================

API_URL = "http://127.0.0.1:8000"
TIMEOUT = 30

st.set_page_config(
    page_title="AirWise | Smart Environment",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# PREMIUM MINIMAL CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #F5F8F6;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

header[data-testid="stHeader"] {
    background: rgba(255,255,255,0.9);
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #E5EDE7;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #244B38;
}

[data-testid="stSidebar"] input {
    background: #F6FAF7 !important;
    color: #173D2D !important;
    caret-color: #176B43 !important;
    border: 1px solid #DCE8DF !important;
}

[data-testid="stSidebar"] [data-testid="stNumberInput"] button {
    color: #174D35 !important;
    background: #EAF4ED !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: transparent;
    border-radius: 9px;
    padding: 7px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #EDF6EF;
}

[data-testid="stSidebar"] .stButton button {
    background: #176B43 !important;
    color: #FFFFFF !important;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 44px;
}

/* General headings */

h1, h2, h3 {
    color: #173F2C !important;
    font-weight: 750 !important;
}

p {
    color: #63776A;
}

/* Metric cards */

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E3ECE5;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 4px 14px rgba(25,70,45,0.04);
}

div[data-testid="stMetricLabel"] {
    color: #657C6C !important;
}

div[data-testid="stMetricValue"] {
    color: #174D35 !important;
    font-weight: 800;
}

/* Custom cards */

.aw-card {
    background: #FFFFFF;
    border: 1px solid #E3ECE5;
    border-radius: 17px;
    padding: 22px;
    box-shadow: 0 4px 15px rgba(25,70,45,0.04);
    margin-bottom: 12px;
}

.aw-hero {
    background: linear-gradient(110deg, #E2F3E6, #F5FBF6);
    border: 1px solid #D8EBDD;
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 20px;
}

.aw-hero h2 {
    color: #174D35 !important;
    font-size: 30px;
}

.aw-hero p {
    color: #577263 !important;
    font-size: 15px;
}

.aw-label {
    color: #74877A;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

.aw-number {
    font-size: 35px;
    color: #176B43;
    font-weight: 800;
}

.aw-feature {
    background: #FFFFFF;
    border: 1px solid #E2ECE4;
    border-radius: 16px;
    padding: 20px;
    min-height: 155px;
}

.aw-feature h3 {
    font-size: 18px;
}

.aw-feature p {
    font-size: 14px;
    color: #718276;
}

.aw-footer {
    background: #E8F4EB;
    padding: 17px 22px;
    border-radius: 13px;
    color: #315B43;
    margin-top: 35px;
}

.stButton button {
    border-radius: 10px;
    font-weight: 650;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E2ECE4;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def safe_number(value):

    try:
        if value is None:
            return None

        return float(value)

    except (ValueError, TypeError):
        return None


def get_aqi_category(aqi):

    if aqi is None:
        return "Unavailable", "AQI data is unavailable."

    if aqi <= 50:
        return "Good", "Air quality is generally satisfactory."

    elif aqi <= 100:
        return "Moderate", "Air quality is acceptable for most people."

    elif aqi <= 150:
        return (
            "Unhealthy for Sensitive Groups",
            "Sensitive individuals should reduce prolonged outdoor exertion."
        )

    elif aqi <= 200:
        return "Unhealthy", "Consider reducing prolonged outdoor activity."

    elif aqi <= 300:
        return "Very Unhealthy", "Follow local air-quality guidance."

    return "Hazardous", "Follow local health guidance."


def get_freshness(timestamp):

    if not timestamp:
        return "Timestamp unavailable"

    try:
        recorded = datetime.fromisoformat(
            str(timestamp).replace("Z", "+00:00")
        )

        if recorded.tzinfo:
            now = datetime.now(recorded.tzinfo)
        else:
            now = datetime.now()

        age = (now - recorded).total_seconds() / 60

        if age < 0:
            return "Timestamp needs verification"

        if age <= 90:
            return "Recent hourly data"

        return "Data may be outdated"

    except (ValueError, TypeError):
        return "Timestamp unavailable"


def make_chart_layout(fig):

    fig.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#456451"
        ),
        margin=dict(l=20, r=20, t=50, b=20),
        height=330
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#E3ECE5"
    )

    fig.update_yaxes(
        gridcolor="#EDF2EE",
        zeroline=False
    )

    return fig


def get_api_data(endpoint, params=None, timeout=TIMEOUT):

    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=timeout
    )

    response.raise_for_status()

    return response.json()


def show_page_heading(title, description):

    st.title(title)
    st.caption(description)
    st.divider()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding:8px 4px 20px 4px;">
        <h1 style="color:#176B43 !important;
        font-size:30px;margin-bottom:0;">
        🌿 AirWise
        </h1>
        <p style="font-size:13px;color:#789080;">
        Intelligent Environment Platform
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### NAVIGATION")

    pages = [
        "🏠 Dashboard",
        "📊 History & Analytics",
        "📍 Location Monitoring",
        "🌍 Location Comparison",
        "🤖 AQI Prediction",
        "ℹ️ About AirWise"
    ]

    page = st.radio(
        "Navigate",
        pages,
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### 📍 Location Settings")

    location = st.text_input(
        "Location Name",
        value=st.session_state.get("location", "Chennai")
    )

    latitude = st.number_input(
        "Latitude",
        value=float(st.session_state.get("latitude", 13.0827)),
        format="%.4f"
    )

    longitude = st.number_input(
        "Longitude",
        value=float(st.session_state.get("longitude", 80.2707)),
        format="%.4f"
    )

    fetch_button = st.button(
        "🌍 Fetch Live Air Quality",
        use_container_width=True
    )

    st.divider()

    st.caption("DATA SOURCE")
    st.markdown("**Open-Meteo API**")
    st.caption("Powered by Python • FastAPI • Streamlit")


# ==========================================
# FETCH LIVE DATA
# ==========================================

if fetch_button:

    try:

        with st.spinner("Fetching latest air quality data..."):

            result = get_api_data(
                "/air-quality",
                {
                    "latitude": latitude,
                    "longitude": longitude
                }
            )

            current_data = result.get(
                "air_quality", {}
            ).get("current", {})

            if not isinstance(current_data, dict) or not current_data:
                raise ValueError("Air quality data is unavailable.")

            st.session_state["air_data"] = current_data
            st.session_state["location"] = location
            st.session_state["latitude"] = latitude
            st.session_state["longitude"] = longitude

        st.sidebar.success("Live data updated!")

    except requests.exceptions.RequestException as error:
        st.sidebar.error(f"Backend connection error: {error}")

    except (ValueError, KeyError, TypeError) as error:
        st.sidebar.error(f"Data error: {error}")


# ==========================================
# LOAD SESSION DATA
# ==========================================

has_air_data = "air_data" in st.session_state

data = st.session_state.get("air_data", {})

current_location = st.session_state.get("location", location)
current_latitude = st.session_state.get("latitude", latitude)
current_longitude = st.session_state.get("longitude", longitude)

aqi = safe_number(data.get("us_aqi"))

category, advice = get_aqi_category(aqi)

recorded_at = data.get("time")

freshness = get_freshness(recorded_at)


# ==========================================
# DASHBOARD
# ==========================================

if page == "🏠 Dashboard":

    show_page_heading(
        "Air Quality Dashboard",
        "Your environmental overview and air quality insights."
    )

    # HERO SECTION

    st.markdown(f"""
    <div class="aw-hero">
        <div class="aw-label">SMART ENVIRONMENT MONITORING</div>
        <h2>Welcome to {current_location} 🌿</h2>
        <p>
        Monitor air pollution, explore environmental information
        and understand air quality around your location.
        </p>
        <span style="
            background:#D8F1DE;
            color:#176B43;
            padding:8px 15px;
            border-radius:20px;
            font-weight:700;">
            ● {category}
        </span>
    </div>
    """, unsafe_allow_html=True)

    # NO DATA STATE

    if not has_air_data:

        st.info(
            "No live measurements loaded yet. "
            "Choose your location in the sidebar and click "
            "'Fetch Live Air Quality'."
        )

        st.subheader("Explore AirWise")

        c1, c2, c3 = st.columns(3)

        with c1:
            st.markdown("""
            <div class="aw-feature">
                <h3>🌫️ Live Monitoring</h3>
                <p>View current pollutant measurements
                for your selected location.</p>
            </div>
            """, unsafe_allow_html=True)

        with c2:
            st.markdown("""
            <div class="aw-feature">
                <h3>📊 Smart Analytics</h3>
                <p>Explore historical air quality records
                through interactive charts.</p>
            </div>
            """, unsafe_allow_html=True)

        with c3:
            st.markdown("""
            <div class="aw-feature">
                <h3>📍 Location Insights</h3>
                <p>Monitor locations and compare
                air quality across supported cities.</p>
            </div>
            """, unsafe_allow_html=True)

    else:

        # AQI AND METRICS

        st.subheader("🌿 Air Quality Overview")

        left, right = st.columns([1, 2])

        with left:

            gauge_value = aqi if aqi is not None else 0

            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=gauge_value,
                title={"text": "US AQI"},
                gauge={
                    "axis": {"range": [0, 300]},
                    "bar": {"color": "#238653"},
                    "steps": [
                        {"range": [0, 50], "color": "#DDF3E3"},
                        {"range": [50, 100], "color": "#F5F1C9"},
                        {"range": [100, 150], "color": "#F9E4CC"},
                        {"range": [150, 200], "color": "#F5DADA"},
                        {"range": [200, 300], "color": "#E8DDF4"}
                    ]
                }
            ))

            fig.update_layout(
                height=270,
                paper_bgcolor="white",
                margin=dict(l=25, r=25, t=50, b=10)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.markdown(
                f"**Air quality:** {category}"
            )

        with right:

            pollutants = [
                ("PM2.5", "pm2_5"),
                ("PM10", "pm10"),
                ("Carbon Monoxide", "carbon_monoxide"),
                ("Nitrogen Dioxide", "nitrogen_dioxide"),
                ("Ozone", "ozone")
            ]

            metric_cols = st.columns(2)

            for index, (label, key) in enumerate(pollutants):

                value = safe_number(data.get(key))

                display = (
                    f"{value:.1f}"
                    if value is not None
                    else "N/A"
                )

                with metric_cols[index % 2]:

                    st.metric(label, display)

            st.caption("Pollutant units are provided by the data source.")

        st.divider()

        # GUIDANCE AND LOCATION

        left, right = st.columns(2)

        with left:

            st.subheader("🌳 Air Quality Guidance")

            st.markdown(f"""
            <div class="aw-card">
                <h3>{category}</h3>
                <p>{advice}</p>
                <p style="font-size:12px;color:#849487;">
                General environmental information.
                Follow local health guidance.
                </p>
            </div>
            """, unsafe_allow_html=True)

        with right:

            st.subheader("📍 Monitoring Information")

            st.markdown(f"""
            <div class="aw-card">
                <h3>{current_location}</h3>
                <p>Latitude: {current_latitude}</p>
                <p>Longitude: {current_longitude}</p>
                <p>Data status: <b>{freshness}</b></p>
                <p>Updated: {recorded_at or "Unavailable"}</p>
            </div>
            """, unsafe_allow_html=True)

        st.divider()

        st.subheader("🗺️ Monitoring Location")

        map_data = pd.DataFrame({
            "latitude": [current_latitude],
            "longitude": [current_longitude]
        })

        st.map(map_data)

    st.caption(
        "AQI values use the US AQI scale, not India's CPCB AQI."
    )


# ==========================================
# HISTORY & ANALYTICS
# ==========================================

elif page == "📊 History & Analytics":

    show_page_heading(
        "History & Analytics",
        "Explore saved air quality measurements and historical trends."
    )

    if not has_air_data:

        st.info("Fetch live data first to load your location.")

    else:

        try:

            result = get_api_data(
                "/history",
                {
                    "latitude": current_latitude,
                    "longitude": current_longitude
                }
            )

            history = result.get("history", [])

            if history:

                df = pd.DataFrame(history)

                if "us_aqi" in df.columns:

                    df["us_aqi"] = pd.to_numeric(
                        df["us_aqi"],
                        errors="coerce"
                    )

                    df = df.dropna(subset=["us_aqi"])

                if not df.empty:

                    c1, c2, c3 = st.columns(3)

                    c1.metric("Total Records", len(df))

                    average = (
                        df["us_aqi"].mean()
                        if "us_aqi" in df.columns
                        else None
                    )

                    c2.metric(
                        "Average US AQI",
                        f"{average:.1f}" if average is not None else "N/A"
                    )

                    latest = (
                        df["us_aqi"].iloc[-1]
                        if "us_aqi" in df.columns
                        else None
                    )

                    c3.metric(
                        "Latest US AQI",
                        f"{latest:.1f}" if latest is not None else "N/A"
                    )

                    st.divider()

                    if "recorded_at" in df.columns and "us_aqi" in df.columns:

                        st.subheader("📈 AQI Trend")

                        chart_df = df.sort_values("recorded_at")

                        fig = px.line(
                            chart_df,
                            x="recorded_at",
                            y="us_aqi",
                            markers=True,
                            title="Historical US AQI",
                            labels={
                                "recorded_at": "Recorded Time",
                                "us_aqi": "US AQI"
                            }
                        )

                        fig.update_traces(
                            line_color="#238653",
                            line_width=3
                        )

                        st.plotly_chart(
                            make_chart_layout(fig),
                            use_container_width=True
                        )

                    st.subheader("📋 Saved Measurements")

                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.caption(
                        "Repeated fetches within the same hour may "
                        "share the same timestamp and are not independent "
                        "hourly measurements."
                    )

                else:

                    st.info("No valid historical AQI values available.")

            else:

                st.info("No historical records available yet.")

        except requests.exceptions.RequestException as error:

            st.error(f"History API error: {error}")

        except (ValueError, KeyError, TypeError) as error:

            st.error(f"History data error: {error}")


# ==========================================
# LOCATION MONITORING
# ==========================================

elif page == "📍 Location Monitoring":

    show_page_heading(
        "Location Monitoring",
        "View the coordinates and monitoring area for your selected location."
    )

    st.markdown(f"""
    <div class="aw-hero">
        <div class="aw-label">CURRENT MONITORING AREA</div>
        <h2>📍 {current_location}</h2>
        <p>Explore your selected monitoring coordinates.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    c1.metric("Latitude", f"{current_latitude:.4f}")
    c2.metric("Longitude", f"{current_longitude:.4f}")

    st.subheader("🗺️ Location Map")

    map_data = pd.DataFrame({
        "latitude": [current_latitude],
        "longitude": [current_longitude]
    })

    st.map(map_data)

    st.info(
        "To monitor another location, update the location name "
        "and coordinates in the sidebar, then fetch live data."
    )


# ==========================================
# LOCATION COMPARISON
# ==========================================

elif page == "🌍 Location Comparison":

    show_page_heading(
        "Location Comparison",
        "Compare available air quality information across cities."
    )

    try:

        with st.spinner("Loading city comparison..."):

            result = get_api_data(
                "/compare",
                timeout=60
            )

        comparison = result.get("comparison", [])

        if comparison:

            df = pd.DataFrame(comparison)

            # Support either city or location as the name column

            name_column = (
                "location"
                if "location" in df.columns
                else "city"
            )

            if name_column not in df.columns:
                st.error("City name field is missing in comparison data.")

            elif "us_aqi" not in df.columns:
                st.error("US AQI field is missing in comparison data.")

            else:

                df["us_aqi"] = pd.to_numeric(
                    df["us_aqi"],
                    errors="coerce"
                )

                st.subheader("🏙️ City-wise Overview")

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

                chart_df = df.dropna(subset=["us_aqi"])

                if not chart_df.empty:

                    st.subheader("📊 AQI Comparison")

                    fig = px.bar(
                        chart_df,
                        x=name_column,
                        y="us_aqi",
                        color=name_column,
                        text="us_aqi",
                        labels={
                            name_column: "City",
                            "us_aqi": "US AQI"
                        },
                        title="US AQI Across Cities"
                    )

                    st.plotly_chart(
                        make_chart_layout(fig),
                        use_container_width=True
                    )

                    available_pollutants = [
                        col for col in [
                            "pm2_5",
                            "pm10",
                            "carbon_monoxide",
                            "nitrogen_dioxide",
                            "ozone"
                        ]
                        if col in df.columns
                    ]

                    if available_pollutants:

                        st.subheader("🌫️ Pollutant Comparison")

                        pollutant = st.selectbox(
                            "Select pollutant",
                            available_pollutants
                        )

                        df[pollutant] = pd.to_numeric(
                            df[pollutant],
                            errors="coerce"
                        )

                        pollutant_df = df.dropna(
                            subset=[pollutant]
                        )

                        if not pollutant_df.empty:

                            fig = px.bar(
                                pollutant_df,
                                x=name_column,
                                y=pollutant,
                                color=name_column,
                                title=f"{pollutant} Across Cities"
                            )

                            st.plotly_chart(
                                make_chart_layout(fig),
                                use_container_width=True
                            )

        else:

            st.warning("No comparison data available.")

    except requests.exceptions.RequestException as error:

        st.error(f"Comparison API error: {error}")

    except (ValueError, KeyError, TypeError) as error:

        st.error(f"Comparison data error: {error}")


# ==========================================
# AQI PREDICTION
# ==========================================

elif page == "🤖 AQI Prediction":

    show_page_heading(
        "AQI Prediction",
        "Generate a demonstration US AQI estimate using pollutant inputs."
    )

    st.markdown("""
    <div class="aw-hero">
        <div class="aw-label">MACHINE LEARNING MODULE</div>
        <h2>🤖 AirWise Prediction Studio</h2>
        <p>Enter pollutant values to generate a demo estimate.</p>
    </div>
    """, unsafe_allow_html=True)

    st.warning(
        "This model uses synthetic sample training data. "
        "Its estimates are for demonstration only and are not "
        "reliable real-world forecasts."
    )

    city = st.selectbox(
        "Select City",
        ["Chennai", "Bangalore", "Coimbatore"]
    )

    st.subheader("Pollutant Inputs")

    col1, col2 = st.columns(2)

    with col1:

        pm2_5 = st.number_input(
            "PM2.5",
            min_value=0.0,
            value=35.0
        )

        pm10 = st.number_input(
            "PM10",
            min_value=0.0,
            value=50.0
        )

        carbon_monoxide = st.number_input(
            "Carbon Monoxide",
            min_value=0.0,
            value=220.0
        )

    with col2:

        nitrogen_dioxide = st.number_input(
            "Nitrogen Dioxide",
            min_value=0.0,
            value=10.0
        )

        ozone = st.number_input(
            "Ozone",
            min_value=0.0,
            value=75.0
        )

    if st.button(
        "🤖 Generate AQI Estimate",
        use_container_width=True
    ):

        try:

            with st.spinner("Generating estimate..."):

                result = get_api_data(
                    "/predict-city",
                    {
                        "city": city,
                        "pm2_5": pm2_5,
                        "pm10": pm10,
                        "carbon_monoxide": carbon_monoxide,
                        "nitrogen_dioxide": nitrogen_dioxide,
                        "ozone": ozone
                    }
                )

            predicted_aqi = safe_number(
                result.get("predicted_us_aqi")
            )

            if predicted_aqi is not None:

                st.success("Estimate generated successfully!")

                st.metric(
                    "Predicted US AQI",
                    f"{predicted_aqi:.1f}"
                )

                st.write("Selected City:", result.get("city", city))

                pred_category, pred_advice = get_aqi_category(
                    predicted_aqi
                )

                st.info(
                    f"Demo category: {pred_category}. {pred_advice}"
                )

            else:

                st.error("Prediction value was not returned by the API.")

            st.warning(
                "Demonstration estimate only. The model was trained "
                "using synthetic sample data."
            )

        except requests.exceptions.RequestException as error:

            st.error(f"Prediction API error: {error}")

        except (ValueError, KeyError, TypeError) as error:

            st.error(f"Prediction data error: {error}")


# ==========================================
# ABOUT AIRWISE
# ==========================================

elif page == "ℹ️ About AirWise":

    show_page_heading(
        "About AirWise",
        "Understanding our intelligent environmental monitoring platform."
    )

    st.markdown("""
    <div class="aw-hero">
        <h2>🌿 AirWise</h2>
        <p>
        Intelligent Air Quality Monitoring & Safe Activity Planner.
        </p>
        <p>
        AirWise brings air quality information, historical analytics,
        location monitoring and machine learning demonstrations
        into one platform.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("✨ Platform Features")

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("""
        <div class="aw-feature">
            <h3>🌫️ Live Air Monitoring</h3>
            <p>Retrieve current pollutant information
            from the air quality data source.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="aw-feature">
            <h3>📊 Historical Analytics</h3>
            <p>Explore stored measurements using
            interactive data visualizations.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="aw-feature">
            <h3>🤖 ML Demonstration</h3>
            <p>Explore a sample machine learning
            AQI estimation workflow.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:

        st.markdown("""
        <div class="aw-feature">
            <h3>📍 Location Monitoring</h3>
            <p>View the coordinates and monitoring
            area for a selected location.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="aw-feature">
            <h3>🌍 City Comparison</h3>
            <p>Compare available pollutant and AQI
            information across supported cities.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="aw-feature">
            <h3>🌳 Activity Guidance</h3>
            <p>Understand general air-quality
            categories and guidance.</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("🛠️ Technology Stack")

    technologies = pd.DataFrame({
        "Technology": [
            "Python",
            "Streamlit",
            "FastAPI",
            "SQLite",
            "Pandas",
            "Plotly",
            "Scikit-learn",
            "Open-Meteo"
        ],
        "Purpose": [
            "Programming Language",
            "Frontend Development",
            "Backend API",
            "Database",
            "Data Processing",
            "Interactive Visualization",
            "Machine Learning",
            "Air Quality Data Source"
        ]
    })

    st.dataframe(
        technologies,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "AirWise displays US AQI values. These are not India's CPCB AQI values."
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="aw-footer">
    <b>🌿 AirWise</b> · Intelligent Environment Platform
    <span style="float:right;">
    Python · Streamlit · FastAPI · Open-Meteo
    </span>
</div>
""", unsafe_allow_html=True)
