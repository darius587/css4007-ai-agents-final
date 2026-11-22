from datetime import date

from pydantic import ValidationError

from llm_json import Complete, ask_structured
from models import PartialRequest, TravelRequest


def _prompt() -> str:
    return (
        "Extract travel request fields from the user's text. "
        "Reply with a single JSON object, no markdown:\n"
        '{"destination": string|null, "days": integer|null, '
        '"start_date": "YYYY-MM-DD"|null, "end_date": "YYYY-MM-DD"|null, '
        '"budget": number|null, "currency": "USD", "interests": [string]}\n'
        "Use null for anything the user did not state. Never guess. "
        f"Today is {date.today().isoformat()}."
    )


def parse_travel_request(complete: Complete, text: str) -> PartialRequest:
    messages = [
        {"role": "system", "content": _prompt()},
        {"role": "user", "content": text},
    ]
    return ask_structured(complete, messages, PartialRequest)


def check_request(partial: PartialRequest) -> tuple[TravelRequest | None, str | None]:
    """Возвращает (запрос, None) или (None, уточняющий вопрос)."""
    missing = []
    if not partial.destination:
        missing.append("destination")
    if partial.days is None:
        missing.append("trip length (days or dates)")
    if partial.budget is None:
        missing.append("budget")
    if missing:
        return None, "I need a bit more information: " + ", ".join(missing) + "."

    try:
        request = TravelRequest(
            destination=partial.destination,
            days=partial.days,
            budget=partial.budget,
            currency=partial.currency,
            start_date=partial.start_date,
            interests=partial.interests,
        )
    except ValidationError:
        return None, ("Please check your request: the trip must be 1-14 days, "
                      "the budget must be positive and the destination non-empty.")
    return request, None