import httpx
from typing import Optional
from schemas.weather import WeatherMetrics, CropWeatherAdvisory, WeatherAdvisoryResponse

async def get_coordinates_from_ip(client_ip: Optional[str] = None) -> tuple[float, float, str]:
    """Auto-detect latitude, longitude, and city name based on caller IP."""
    try:
        # Use ip-api (free, no key required)
        query_url = f"http://ip-api.com/json/{client_ip}" if client_ip and client_ip != "127.0.0.1" else "http://ip-api.com/json/"
        async with httpx.AsyncClient() as client:
            res = await client.get(query_url, timeout=5.0)
            if res.status_code == 200:
                data = res.json()
                if data.get("status") == "success":
                    return float(data.get("lat", 13.6288)), float(data.get("lon", 79.4192)), data.get("city", "Tirupati Region")
    except Exception:
        pass
    # Default fallback
    return 13.6288, 79.4192, "Andhra Pradesh (Default)"

async def fetch_weather_and_generate_advisory(
    latitude: Optional[float] = None, 
    longitude: Optional[float] = None,
    client_ip: Optional[str] = None
) -> WeatherAdvisoryResponse:

    region_label = "Custom Coordinates"
    if latitude is None or longitude is None:
        latitude, longitude, region_label = await get_coordinates_from_ip(client_ip)

    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}&"
        f"current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"
    )

    async with httpx.AsyncClient() as http_client:
        response = await http_client.get(url, timeout=10.0)
        if response.status_code != 200:
            raise Exception(f"Open-Meteo API error: {response.status_code}")
        data = response.json()

    current = data.get("current", {})
    temp = float(current.get("temperature_2m", 28.0))
    humidity = int(current.get("relative_humidity_2m", 65))
    rain = float(current.get("precipitation", 0.0))
    wind = float(current.get("wind_speed_10m", 5.0))

    weather_data = WeatherMetrics(
        temperature_c=temp,
        relative_humidity_percent=humidity,
        precipitation_mm=rain,
        wind_speed_kmh=wind
    )

    advisories: list[CropWeatherAdvisory] = []

    if humidity >= 75 or rain > 0.0:
        advisories.append(
            CropWeatherAdvisory(
                crop="Paddy / వరి",
                risk_level="HIGH",
                predicted_threats=["Neck & Leaf Blast (అగ్గి తెగులు)", "Bacterial Leaf Blight (బాక్టీరియా ఆకు ఎండు తెగులు)"],
                advisory_en=f"Relative humidity is {humidity}%. High risk of blast and blight. Avoid excess nitrogen top-dressing.",
                advisory_te=f"గాలిలో తేమ శాతం {humidity}% గా ఉంది. అగ్గి తెగులు మరియు బాక్టీరియా వ్యాప్తి చెందే ప్రమాదం ఉంది. అధిక నత్రజని వాడకాన్ని తగ్గించండి."
            )
        )
        advisories.append(
            CropWeatherAdvisory(
                crop="Chilli / మిరప",
                risk_level="HIGH",
                predicted_threats=["Anthracnose Fruit Rot (కాయకుళ్ళు / కొమ్మ ఎండు)"],
                advisory_en=f"High humidity ({humidity}%) triggers Anthracnose spread. Ensure proper drainage.",
                advisory_te=f"అధిక తేమ వల్ల కాయకుళ్ళు మరియు కొమ్మ ఎండు తెగులు వ్యాపిస్తుంది. పొలంలో నీరు నిల్వ ఉండకుండా చూసుకోండి."
            )
        )
    elif temp > 30.0 and humidity < 60:
        advisories.append(
            CropWeatherAdvisory(
                crop="Cotton / పత్తి",
                risk_level="HIGH",
                predicted_threats=["Thrips (తామర పురుగులు)", "Whiteflies (తెల్లదోమ)", "Mites (నల్లి)"],
                advisory_en=f"Warm temperature ({temp}°C) and low humidity ({humidity}%) favor sucking pest growth. Install sticky traps.",
                advisory_te=f"ఎక్కువ ఉష్ణోగ్రత ({temp}°C) మరియు తక్కువ తేమ ({humidity}%) వల్ల రసం పీల్చే పురుగుల ఉధృతి పెరుగుతుంది. జిగురు అట్టలను ఏర్పాటు చేయండి."
            )
        )
    else:
        advisories.append(
            CropWeatherAdvisory(
                crop="General Crops / సాధారణ పంటలు",
                risk_level="LOW",
                predicted_threats=["No immediate weather threats"],
                advisory_en=f"Weather conditions are normal ({temp}°C, {humidity}% humidity). Suitable for scheduled farm activities.",
                advisory_te=f"వాతావరణం అనుకూలంగా ఉంది ({temp}°C, {humidity}% తేమ). సాధారణ వ్యవసాయ పనులకు అనువైన సమయం."
            )
        )

    return WeatherAdvisoryResponse(
        success=True,
        location={"latitude": latitude, "longitude": longitude, "region": region_label},
        current_weather=weather_data,
        advisories=advisories
    )