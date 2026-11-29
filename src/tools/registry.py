import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from tools.places import search_places
from tools.weather import get_weather
from tools.cost import estimate_cost
from tools.itinerary import optimize_itinerary


# Argument validation models

class ToolArguments(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
    )


class SearchPlacesArgs(ToolArguments):
    city: str = Field(
        min_length=2,
        max_length=100,
    )

    interests: list[str] = Field(
        max_length=10,
    )

    limit: int = Field(
        default=10,
        ge=1,
        le=20,
    )


class GetWeatherArgs(ToolArguments):
    city: str = Field(
        min_length=2,
        max_length=100,
    )

    start_date: str = Field(
        pattern=r"^\d{4}-\d{2}-\d{2}$",
    )

    end_date: str = Field(
        pattern=r"^\d{4}-\d{2}-\d{2}$",
    )


class EstimateCostArgs(ToolArguments):
    days: int = Field(
        ge=1,
        le=14,
    )

    daily_budget: float = Field(
        gt=0,
        le=1_000_000_000,
    )

    transport_cost: float = Field(
        ge=0,
        le=1_000_000_000,
    )

    currency: Literal[
        "USD",
        "EUR",
        "KZT",
        "GBP",
        "TRY",
        "RUB",
        "AED",
        "JPY",
        "CNY",
    ] = "USD"


class PlaceArgs(ToolArguments):
    name: str = Field(
        min_length=1,
        max_length=500,
    )

    category: str = Field(
        default="unknown",
        max_length=200,
    )

    latitude: float = Field(
        ge=-90,
        le=90,
    )

    longitude: float = Field(
        ge=-180,
        le=180,
    )

    address: str = Field(
        default="",
        max_length=1000,
    )

    source: str = Field(
        default="",
        max_length=100,
    )

    url: str | None = Field(
        default=None,
        max_length=500,
    )

    attribution: str = Field(
        default="",
        max_length=500,
    )

    place_id: str | None = Field(
        default=None,
        max_length=500,
    )


class OptimizeItineraryArgs(ToolArguments):
    places: list[PlaceArgs] = Field(
        max_length=20,
    )

    days: int = Field(
        ge=1,
        le=14,
    )

    budget: float = Field(
        ge=0,
        le=1_000_000_000,
    )

    interests: list[str] = Field(
        max_length=10,
    )


# Registered tools

TOOL_REGISTRY = {
    "search_places": {
        "function": search_places,
        "schema": SearchPlacesArgs,
        "description": (
            "Find real tourist attractions, museums, "
            "parks, restaurants and other places in a city "
            "using Geoapify. Returns names, coordinates, "
            "categories, addresses and source links. "
            "Does not verify prices or opening hours."
        ),
    },

    "get_weather": {
        "function": get_weather,
        "schema": GetWeatherArgs,
        "description": (
            "Get a real daily weather forecast for a city "
            "using Open-Meteo. Dates must use YYYY-MM-DD. "
            "Only call when travel dates are known. "
            "Forecasts outside the supported range "
            "are unavailable."
        ),
    },

    "estimate_cost": {
        "function": estimate_cost,
        "schema": EstimateCostArgs,
        "description": (
            "Calculate a travel budget allocation. "
            "Total equals days multiplied by daily_budget "
            "plus transport_cost. Transport is a separate "
            "total expense, not a daily expense. "
            "Returns accommodation, food, activities, "
            "transport and reserve allocations. "
            "These are budget allocations, "
            "not verified market prices."
        ),
    },

    "optimize_itinerary": {
        "function": optimize_itinerary,
        "schema": OptimizeItineraryArgs,
        "description": (
            "Build a multi-day itinerary from real places "
            "previously returned by search_places. "
            "Use the activities allocation from estimate_cost "
            "as the budget argument, not the total trip budget. "
            "Uses geographic distance and user interests. "
            "Never invent places or coordinates. "
            "Distances are straight-line estimates."
        ),
    },
}


# Tool definitions for LLM

def get_tool_definitions() -> list[dict]:
    """Return OpenAI-compatible tool definitions."""

    definitions = []

    for name, tool in TOOL_REGISTRY.items():
        definitions.append({
            "type": "function",
            "function": {
                "name": name,
                "description": tool["description"],
                "parameters": (
                    tool["schema"].model_json_schema()
                ),
            },
        })

    return definitions


# Safe tool execution

MAX_ARGUMENT_LENGTH = 50_000


def execute_tool(
    name: str,
    arguments: str | dict,
) -> dict:
    """Validate and execute an allowed tool."""

    if not isinstance(name, str) or name not in TOOL_REGISTRY:
        return {
            "status": "error",
            "error_type": "unauthorized_tool",
            "message": "Tool is not allowed.",
        }

    tool = TOOL_REGISTRY[name]

    try:
        if isinstance(arguments, str):
            if len(arguments) > MAX_ARGUMENT_LENGTH:
                return {
                    "status": "error",
                    "error_type": "invalid_arguments",
                    "message": "Tool arguments are too large.",
                }

            arguments = json.loads(arguments)

        if not isinstance(arguments, dict):
            return {
                "status": "error",
                "error_type": "invalid_arguments",
                "message": "Arguments must be a JSON object.",
            }

        validated = tool["schema"].model_validate(
            arguments
        )

        validated_args = validated.model_dump()

    except json.JSONDecodeError:
        return {
            "status": "error",
            "error_type": "invalid_json",
            "message": "Invalid JSON arguments.",
        }

    except ValidationError as error:
        return {
            "status": "error",
            "error_type": "validation_error",
            "message": "Tool argument validation failed.",
            "details": [
                {
                    "field": ".".join(
                        str(part)
                        for part in item["loc"]
                    ),
                    "type": item["type"],
                }
                for item in error.errors()
            ],
        }

    try:
        print(f"[Tool Registry] Executing: {name}")

        result = tool["function"](
            **validated_args
        )

        return {
            "status": "success",
            "tool": name,
            "data": result,
        }

    except ValueError:
        return {
            "status": "error",
            "tool": name,
            "error_type": "invalid_input",
            "message": "The tool rejected its input values.",
        }

    except Exception as error:
        return {
            "status": "error",
            "tool": name,
            "error_type": "execution_error",
            "message": (
                f"Tool execution failed: "
                f"{type(error).__name__}"
            ),
        }
