import os

import httpx
from dotenv import load_dotenv

load_dotenv()

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
PLACES_URL = "https://api.geoapify.com/v2/places"

API_TIMEOUT = 20.0
SEARCH_RADIUS = 5000

INTEREST_CATEGORIES = {
    "history": ["tourism.sights"],
    "culture": ["tourism.sights", "entertainment.museum"],
    "art": ["entertainment.museum", "entertainment.culture"],
    "nature": ["leisure.park", "natural"],
    "architecture": ["tourism.sights"],
    "food": ["catering.restaurant", "catering.cafe"],
    "shopping": ["commercial.shopping_mall"],
    "family": ["entertainment", "leisure.park"],
}


def geocode_city(city: str) -> dict:
    """Find city coordinates using Open-Meteo."""

    if not isinstance(city, str) or not city.strip():
        raise ValueError("City must not be empty.")

    if len(city) > 100:
        raise ValueError("City name is too long.")

    response = httpx.get(
        GEOCODING_URL,
        params={
            "name": city.strip(),
            "count": 1,
            "language": "en",
            "format": "json",
        },
        timeout=API_TIMEOUT,
    )

    response.raise_for_status()

    results = response.json().get("results", [])

    if not results:
        raise ValueError(f"City not found: {city}")

    location = results[0]

    return {
        "name": location["name"],
        "country": location.get("country", ""),
        "latitude": location["latitude"],
        "longitude": location["longitude"],
    }


def get_categories(interests: list[str]) -> list[str]:
    """Convert user interests into supported API categories."""

    categories = set()

    for interest in interests:
        categories.update(
            INTEREST_CATEGORIES.get(
                interest.lower().strip(), []
            )
        )

    if not categories:
        categories.add("tourism.sights")

    return sorted(categories)


def search_places(
    city: str,
    interests: list[str],
    limit: int = 10,
) -> list[dict]:
    """Find real tourist places using Geoapify."""

    if not isinstance(city, str) or not city.strip():
        raise ValueError("City must not be empty.")

    if type(limit) is not int or not 1 <= limit <= 20:
        raise ValueError("Limit must be between 1 and 20.")

    if not isinstance(interests, list):
        raise ValueError("Interests must be a list.")

    if len(interests) > 10:
        raise ValueError("Too many interests.")

    if any(
        not isinstance(item, str) or len(item) > 100
        for item in interests
    ):
        raise ValueError("Invalid interest value.")

    api_key = os.getenv("GEOAPIFY_API_KEY", "").strip()

    if not api_key:
        raise RuntimeError("GEOAPIFY_API_KEY is missing.")

    location = geocode_city(city)

    lat = location["latitude"]
    lon = location["longitude"]

    categories = get_categories(interests)

    print(f"[Places] Searching in {location['name']}")
    print(f"[Places] Categories: {', '.join(categories)}")

    try:
        response = httpx.get(
            PLACES_URL,
            params={
                "categories": ",".join(categories),
                "filter": f"circle:{lon},{lat},{SEARCH_RADIUS}",
                "bias": f"proximity:{lon},{lat}",
                "limit": min(limit * 3, 60),
                "apiKey": api_key,
            },
            timeout=API_TIMEOUT,
        )

        response.raise_for_status()

        data = response.json()

    except httpx.TimeoutException:
        raise RuntimeError(
            "Geoapify request timed out."
        ) from None

    except httpx.HTTPStatusError as error:
        raise RuntimeError(
            f"Geoapify HTTP error: {error.response.status_code}"
        ) from None

    except httpx.RequestError:
        raise RuntimeError(
            "Unable to connect to Geoapify."
        ) from None

    except ValueError:
        raise RuntimeError(
            "Geoapify returned invalid JSON."
        ) from None

    if not isinstance(data, dict):
        raise RuntimeError("Invalid Geoapify response.")

    features = data.get("features")

    if not isinstance(features, list):
        raise RuntimeError("Invalid Geoapify features.")

    places = []
    seen_names = set()

    for feature in features:
        properties = feature.get("properties", {})

        international = properties.get(
            "name_international", {}
        )

        name = (
            international.get("en")
            or properties.get("name")
        )

        if not name:
            continue

        normalized_name = name.strip().casefold()

        if not normalized_name or normalized_name in seen_names:
            continue

        latitude = properties.get("lat")
        longitude = properties.get("lon")

        if latitude is None or longitude is None:
            continue

        seen_names.add(normalized_name)

        place_categories = properties.get("categories", [])

        datasource = properties.get("datasource", {})
        raw = datasource.get("raw", {})

        osm_types = {
            "n": "node",
            "w": "way",
            "r": "relation",
        }

        osm_type = osm_types.get(raw.get("osm_type"))
        osm_id = raw.get("osm_id")

        url = None

        if osm_type and osm_id:
            url = (
                f"https://www.openstreetmap.org/"
                f"{osm_type}/{osm_id}"
            )

        places.append({
            "name": name,
            "category": max(
                place_categories,
                key=len,
                default="unknown",
            ),
            "address": properties.get("formatted", ""),
            "latitude": latitude,
            "longitude": longitude,
            "source": "Geoapify",
            "attribution": datasource.get(
                "attribution", ""
            ),
            "place_id": properties.get("place_id"),
            "url": url,
        })

        if len(places) >= limit:
            break

    print(f"[Places] Found {len(places)} places.")

    return places
