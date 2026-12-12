

import streamlit as st
import pandas as pd
import subprocess
import json
import tempfile
from pathlib import Path

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="India Weather App",
    page_icon="🌦️",
    layout="wide"
)

# ---------------- INDIAN STATES AND CITIES ----------------

locations = {
    "Andhra Pradesh": {
        "Visakhapatnam": (17.6868, 83.2185),
        "Vijayawada": (16.5062, 80.6480)
    },
    "Arunachal Pradesh": {
        "Itanagar": (27.0844, 93.6053)
    },
    "Assam": {
        "Guwahati": (26.1445, 91.7362)
    },
    "Bihar": {
        "Patna": (25.5941, 85.1376)
    },
    "Chhattisgarh": {
        "Raipur": (21.2514, 81.6296)
    },
    "Goa": {
        "Panaji": (15.4909, 73.8278)
    },
    "Gujarat": {
        "Ahmedabad": (23.0225, 72.5714),
        "Surat": (21.1702, 72.8311)
    },
    "Haryana": {
        "Gurugram": (28.4595, 77.0266)
    },
    "Himachal Pradesh": {
        "Shimla": (31.1048, 77.1734)
    },
    "Jharkhand": {
        "Ranchi": (23.3441, 85.3096)
    },
    "Karnataka": {
        "Bengaluru": (12.9716, 77.5946),
        "Mysuru": (12.2958, 76.6394),
        "Mangaluru": (12.9141, 74.8560),
        "Hubballi": (15.3647, 75.1240),
        "Belagavi": (15.8497, 74.4977),
        "Bidar": (17.9104, 77.5199),
        "Kalaburagi": (17.3297, 76.8343)
    },
    "Kerala": {
        "Kochi": (9.9312, 76.2673),
        "Thiruvananthapuram": (8.5241, 76.9366)
    },
    "Madhya Pradesh": {
        "Bhopal": (23.2599, 77.4126),
        "Indore": (22.7196, 75.8577)
    },
    "Maharashtra": {
        "Mumbai": (19.0760, 72.8777),
        "Pune": (18.5204, 73.8567),
        "Nagpur": (21.1458, 79.0882)
    },
    "Manipur": {
        "Imphal": (24.8170, 93.9368)
    },
    "Meghalaya": {
        "Shillong": (25.5788, 91.8933)
    },
    "Mizoram": {
        "Aizawl": (23.7271, 92.7176)
    },
    "Nagaland": {
        "Kohima": (25.6751, 94.1086)
    },
    "Odisha": {
        "Bhubaneswar": (20.2961, 85.8245)
    },
    "Punjab": {
        "Amritsar": (31.6340, 74.8723),
        "Ludhiana": (30.9010, 75.8573)
    },
    "Rajasthan": {
        "Jaipur": (26.9124, 75.7873),
        "Jodhpur": (26.2389, 73.0243)
    },
    "Sikkim": {
        "Gangtok": (27.3389, 88.6065)
    },
    "Tamil Nadu": {
        "Chennai": (13.0827, 80.2707),
        "Coimbatore": (11.0168, 76.9558)
    },
    "Telangana": {
        "Hyderabad": (17.3850, 78.4867),
        "Warangal": (17.9689, 79.5941)
    },
    "Tripura": {
        "Agartala": (23.8315, 91.2868)
    },
    "Uttar Pradesh": {
        "Lucknow": (26.8467, 80.9462),
        "Agra": (27.1767, 78.0081),
        "Varanasi": (25.3176, 82.9739)
    },
    "Uttarakhand": {
        "Dehradun": (30.3165, 78.0322)
    },
    "West Bengal": {
        "Kolkata": (22.5726, 88.3639),
        "Darjeeling": (27.0410, 88.2663)
    },

    # Union Territories

    "Andaman and Nicobar Islands": {
        "Port Blair": (11.6234, 92.7265)
    },
    "Chandigarh": {
        "Chandigarh": (30.7333, 76.7794)
    },
    "Dadra and Nagar Haveli and Daman and Diu": {
        "Daman": (20.3974, 72.8328),
        "Silvassa": (20.2766, 73.0083)
    },
    "Delhi": {
        "New Delhi": (28.6139, 77.2090)
    },
    "Jammu and Kashmir": {
        "Srinagar": (34.0837, 74.7973),
        "Jammu": (32.7266, 74.8570)
    },
    "Ladakh": {
        "Leh": (34.1526, 77.5771)
    },
    "Lakshadweep": {
        "Kavaratti": (10.5667, 72.6417)
    },
    "Puducherry": {
        "Puducherry": (11.9416, 79.8083)
    }
}

# ---------------- WEATHER DESCRIPTION ----------------

def weather_description(code):

    descriptions = {
        0: "Clear Sky ☀️",
        1: "Mainly Clear 🌤️",
        2: "Partly Cloudy ⛅",
        3: "Cloudy ☁️",
        45: "Fog 🌫️",
        48: "Fog 🌫️",
        51: "Light Drizzle 🌦️",
        53: "Drizzle 🌦️",
        55: "Heavy Drizzle 🌧️",
        61: "Light Rain 🌧️",
        63: "Moderate Rain 🌧️",
        65: "Heavy Rain 🌧️",
        71: "Light Snow ❄️",
        73: "Snow ❄️",
        75: "Heavy Snow ❄️",
        80: "Rain Showers 🌦️",
        81: "Rain Showers 🌧️",
        82: "Heavy Showers ⛈️",
        95: "Thunderstorm ⛈️",
        96: "Thunderstorm with Hail ⛈️",
        99: "Heavy Thunderstorm ⛈️"
    }

    return descriptions.get(code, "Weather unavailable")


# ---------------- COMPILE JAVA ----------------

@st.cache_resource
def compile_java():

    base_dir = Path(__file__).resolve().parent

    # Search for WeatherApp.java in all folders
    java_files = [
        file for file in base_dir.rglob("*")
        if file.is_file()
        and file.name.lower() == "weatherapp.java"
    ]

    if not java_files:
        raise FileNotFoundError(
            "WeatherApp.java is missing from your GitHub repository. "
            "Please upload it inside the Java folder."
        )

    java_file = java_files[0]

    build_dir = Path(tempfile.mkdtemp(
        prefix="india_weather_java_"
    ))

    result = subprocess.run(
        ["javac", "-d", str(build_dir), str(java_file)],
        capture_output=True,
        text=True,
        timeout=60
    )

    if result.returncode != 0:
        raise RuntimeError(
            "Java compilation failed: " + result.stderr
        )

    return build_dir


# ---------------- GET WEATHER FROM JAVA ----------------

def get_weather(latitude, longitude):

    build_dir = compile_java()

    result = subprocess.run(
        [
            "java",
            "-cp",
            str(build_dir),
            "WeatherApp",
            str(latitude),
            str(longitude)
        ],
        capture_output=True,
        text=True,
        timeout=40
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    return json.loads(result.stdout)


# ---------------- CUSTOM DESIGN ----------------


# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #dbeafe, #f8fafc);
    color: #172554;
}

.block-container {
    padding-top: 2rem;
}

.title {
    text-align: center;
    color: #123b66 !important;
    font-size: 44px;
    font-weight: 800;
    margin-bottom: 10px;
}

.subtitle {
    text-align: center;
    color: #334155 !important;
    font-size: 19px;
    font-weight: 600;
    margin-bottom: 30px;
}

.stApp p,
.stApp label,
.stApp h1,
.stApp h2,
.stApp h3,
.stApp [data-testid="stMetricLabel"],
.stApp [data-testid="stMetricValue"] {
    color: #172554 !important;
}

.stSelectbox label {
    color: #123b66 !important;
    font-weight: 700 !important;
}

.stButton > button {
    background-color: #1769aa !important;
    color: white !important;
    border-radius: 10px;
    font-weight: 700;
    border: none;
}

.stButton > button:hover {
    background-color: #0d477a !important;
    color: white !important;
}

[data-testid="stDataFrame"] {
    background-color: white;
    border-radius: 10px;
}

.footer {
    text-align: center;
    color: #334155 !important;
    font-size: 15px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)



# ---------------- APP TITLE ----------------


# ---------------- APP TITLE ----------------

st.markdown(
    '<div class="title">🌤️ Weather App</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Live Weather Across Indian States and Cities'
    '</div>',
    unsafe_allow_html=True
)

st.write("")



# ---------------- STATE AND CITY SELECTION ----------------

col1, col2 = st.columns(2)

with col1:
    state = st.selectbox(
        "📍 Select State / Union Territory",
        sorted(locations.keys())
    )

with col2:
    city = st.selectbox(
        "🏙️ Select City",
        sorted(locations[state].keys())
    )

st.write("")


# ---------------- GET WEATHER BUTTON ----------------

if st.button("🌤️ Get Weather", use_container_width=True):

    latitude, longitude = locations[state][city]

    try:
        with st.spinner("Getting live weather from Java..."):

            data = get_weather(latitude, longitude)

        current = data["current"]
        daily = data["daily"]

        st.success("Weather information loaded successfully!")

        st.markdown(f"## 📍 {city}, {state}")

        st.caption(
            f"Last observation: {current['time']}"
        )

        # CURRENT WEATHER

        st.markdown("### 🌤️ Current Weather")

        st.markdown(
            f"<h1 style='text-align:center;color:#1673cc;'>"
            f"{current['temperature_2m']}°C</h1>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<h3 style='text-align:center;'>"
            f"{weather_description(current['weather_code'])}"
            f"</h3>",
            unsafe_allow_html=True
        )

        # WEATHER DETAILS

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "💧 Humidity",
            f"{current['relative_humidity_2m']}%"
        )

        c2.metric(
            "🌡️ Feels Like",
            f"{current['apparent_temperature']}°C"
        )

        c3.metric(
            "💨 Wind Speed",
            f"{current['wind_speed_10m']} km/h"
        )

        # SEVEN DAY FORECAST

        st.markdown("### 📅 7-Day Weather Forecast")

        forecast = pd.DataFrame({
            "Date": daily["time"],
            "Weather": [
                weather_description(code)
                for code in daily["weather_code"]
            ],
            "Maximum Temperature": daily["temperature_2m_max"],
            "Minimum Temperature": daily["temperature_2m_min"],
            "Rain Probability": daily["precipitation_probability_max"]
        })

        st.dataframe(
            forecast,
            use_container_width=True,
            hide_index=True
        )

        # TEMPERATURE GRAPH

        st.markdown("### 📊 Temperature Forecast")

        chart = pd.DataFrame({
            "Maximum Temperature": daily["temperature_2m_max"],
            "Minimum Temperature": daily["temperature_2m_min"]
        }, index=pd.to_datetime(daily["time"]))

        st.line_chart(chart)

        st.caption(
            "Weather data provided by Open-Meteo API."
        )

    except Exception as error:
        st.error(f"Unable to load weather: {error}")


# ---------------- FOOTER ----------------


# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    '<div class="footer">'
    '</div>',
    unsafe_allow_html=True
)
