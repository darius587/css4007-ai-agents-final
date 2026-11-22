from llm_json import Complete, ask_structured
from models import Itinerary, TravelRequest


def _system_prompt() -> str:
    return (
        "You are a travel planner. Reply with a single JSON object, no markdown:\n"
        '{"destination": str, "currency": str, "days": [{"day": 1, "title": str, '
        '"activities": [{"name": str, "time_of_day": "morning|afternoon|evening", '
        '"estimated_cost": number}]}]}\n'
        "Costs are rough estimates per person in the requested currency. "
        "Do not include a total."
    )


def generate_itinerary(complete: Complete, req: TravelRequest) -> Itinerary:
    def check(plan: Itinerary) -> None:
        if len(plan.days) != req.days:
            raise ValueError(f"expected {req.days} days, got {len(plan.days)}")
        if [d.day for d in plan.days] != list(range(1, req.days + 1)):
            raise ValueError("day numbers must be 1..N in order")
        if plan.total_cost > req.budget:
            raise ValueError(
                f"total cost {plan.total_cost:.0f} exceeds budget {req.budget:.0f}")

    messages = [
        {"role": "system", "content": _system_prompt()},
        {"role": "user", "content":
            f"Destination: {req.destination}; days: {req.days}; "
            f"budget: {req.budget} {req.currency}; "
            f"interests: {', '.join(req.interests) or 'general'}."},
    ]
    return ask_structured(complete, messages, Itinerary, check=check)


def format_itinerary(plan: Itinerary, req: TravelRequest) -> str:
    lines = [f"{plan.destination}: {len(plan.days)} days"]
    for d in plan.days:
        lines.append(f"\nDay {d.day}: {d.title}")
        for a in d.activities:
            lines.append(f"  - {a.time_of_day}: {a.name} (~{a.estimated_cost:.0f} {plan.currency})")
    lines.append(f"\nEstimated total: {plan.total_cost:.0f} / {req.budget:.0f} {plan.currency}")
    lines.append("Note: prices are LLM estimates, not verified (tools come in Week 13).")
    return "\n".join(lines)