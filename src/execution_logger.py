import json

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from agent import AgentState


PROJECT_ROOT = Path(__file__).resolve().parent.parent

LOG_DIRECTORY = PROJECT_ROOT / "logs"

LOG_FILE = LOG_DIRECTORY / "executions.jsonl"


def save_execution(
    state: AgentState,
    model: str,
) -> str:

    LOG_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    execution_id = str(uuid4())

    record = {
        "execution_id": execution_id,

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "model": model,

        "request": (
            state.request.model_dump(mode="json")
            if state.request is not None
            else None
        ),

        "status": state.status,

        "stop_reason": state.stop_reason,

        "iterations": state.iterations,

        "tool_calls": state.tool_calls,

        "itinerary_revisions": (
            state.itinerary_revisions
        ),

        "actions": state.actions,

        "errors": state.errors,

        "state_summary": {
            "places_found": len(state.places),

            "weather_status": (
                state.weather.get("status")
                if state.weather
                else None
            ),

            "cost_calculated": (
                state.cost is not None
            ),

            "itinerary_generated": (
                state.itinerary is not None
            ),

            "total_cost": (
                state.cost.get("total_cost")
                if state.cost
                else None
            ),

            "currency": (
                state.cost.get("currency")
                if state.cost
                else None
            ),

            "within_budget": (
                state.itinerary.get("within_budget")
                if state.itinerary
                else None
            ),
        },
    }

    with LOG_FILE.open(
        "a",
        encoding="utf-8",
    ) as file:

        file.write(
            json.dumps(
                record,
                ensure_ascii=False,
                allow_nan=False,
            ) + "\n"
        )

    return execution_id
