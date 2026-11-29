from datetime import date, timedelta

import httpx

from tools.places import geocode_city

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

API_TIMEOUT = 20.0
MAX_FORECAST_DAYS = 16


def describe_weather(code: int) -> str:
    """Convert WMO weather code into readable text."""

    if code == 0:
        return "Clear sky"

    if code in (1, 2, 3):
        return "Partly cloudy or overcast"

    if code in (45, 48):
        return "Fog"

    if code in (51, 53, 55, 56, 57):
        return "Drizzle"

    if code in (61, 63, 65, 66, 67):
        return "Rain"

    if code in (71, 73, 75, 77):
        return "Snow"

    if code in (80, 81, 82):
        return "Rain showers"

    if code in (85, 86):
        return "Snow showers"

    if code in (95, 96, 99):
        return "Thunderstorm"

    return "Unknown weather condition"


def get_weather(
    city: str,
    start_date: str,
    end_date: str,
) -> dict:
    """Get a real daily weather forecast."""

    if not isinstance(city, str) or not city.strip():
        raise ValueError("City must not be empty.")

    if not isinstance(start_date, str) or not isinstance(end_date, str):
        raise ValueError("Dates must be strings.")

    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)

    except ValueError:
        raise ValueError(
            "Dates must use YYYY-MM-DD format."
        ) from None

    if start.isoformat() != start_date or end.isoformat() != end_date:
        raise ValueError("Dates must use YYYY-MM-DD format.")

    if end < start:
        raise ValueError(
            "End date cannot be before start date."
        )

    if (end - start).days + 1 > 14:
        raise ValueError(
            "Trip duration cannot exceed 14 days."
        )

    today = date.today()

    if start < today:
        raise ValueError(
            "Start date cannot be in the past."
        )

    forecast_end = today + timedelta(
        days=MAX_FORECAST_DAYS - 1
    )

    if end > forecast_end:
        return {
            "status": "unavailable",
            "city": city,
            "start_date": start_date,
            "end_date": end_date,
            "source": "Open-Meteo",
            "message": (
                "The requested dates are outside "
                "the supported forecast range."
            ),
            "daily": [],
        }

    location = geocode_city(city)

    print(f"[Weather] Getting forecast for {city}")
    print(f"[Weather] Dates: {start_date} - {end_date}")

    try:
        response = httpx.get(
            WEATHER_URL,
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "start_date": start_date,
                "end_date": end_date,
                "daily": (
                    "weather_code,"
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_probability_max"
                ),
                "timezone": "auto",
                "temperature_unit": "celsius",
            },
            timeout=API_TIMEOUT,
        )

        response.raise_for_status()
        data = response.json()

    except httpx.TimeoutException:
        raise RuntimeError(
            "Weather API request timed out."
        ) from None

    except httpx.HTTPStatusError as error:
        raise RuntimeError(
            f"Weather API HTTP error: "
            f"{error.response.status_code}"
        ) from None

    except httpx.RequestError:
        raise RuntimeError(
            "Unable to connect to Weather API."
        ) from None

    except ValueError:
        raise RuntimeError(
            "Weather API returned invalid JSON."
        ) from None

    if not isinstance(data, dict):
        raise RuntimeError("Invalid weather response.")

    daily = data.get("daily")

    if not isinstance(daily, dict):
        raise RuntimeError("Daily weather data is missing.")

    required_fields = [
        "time",
        "weather_code",
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_probability_max",
    ]

    expected_dates = [
        (start + timedelta(days=i)).isoformat()
        for i in range((end - start).days + 1)
    ]

    for field in required_fields:
        values = daily.get(field)

        if not isinstance(values, list):
            raise RuntimeError(
                f"Missing weather field: {field}"
            )

        if len(values) != len(expected_dates):
            raise RuntimeError(
                f"Incomplete weather field: {field}"
            )

    if daily["time"] != expected_dates:
        raise RuntimeError("Unexpected forecast dates.")

    forecast = []

    for i, day in enumerate(daily["time"]):
        code = daily["weather_code"][i]

        forecast.append({
            "date": day,
            "temperature_max": daily["temperature_2m_max"][i],
            "temperature_min": daily["temperature_2m_min"][i],
            "rain_probability": daily[
                "precipitation_probability_max"
            ][i],
            "condition": describe_weather(code),
        })

    print(f"[Weather] Received {len(forecast)} forecast days.")

    return {
        "status": "success",
        "city": location["name"],
        "country": location["country"],
        "source": "Open-Meteo",
        "temperature_unit": "Celsius",
        "timezone": data.get("timezone"),
        "daily": forecast,
    }
