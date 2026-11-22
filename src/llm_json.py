import json
from typing import Callable, TypeVar

from pydantic import BaseModel

Complete = Callable[[list[dict]], str]
T = TypeVar("T", bound=BaseModel)


class StructuredOutputError(Exception):
    pass


def extract_json(raw: str) -> str:
    """Достаёт JSON, даже если модель обернула его в ```json ... ```."""
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("no JSON object found in the answer")
    return raw[start : end + 1]


def ask_structured(
    complete: Complete,
    messages: list[dict],
    model_cls: type[T],
    retries: int = 2,
    check: Callable[[T], None] | None = None,
) -> T:
    messages = list(messages)
    last_error = "unknown"
    for _ in range(retries + 1):
        raw = complete(messages)
        try:
            obj = model_cls.model_validate(json.loads(extract_json(raw)))
            if check:
                check(obj)  # бизнес-проверки: бросает ValueError
            return obj
        except ValueError as e:  # JSONDecodeError и pydantic ValidationError тоже ValueError
            last_error = str(e)[:500]
            messages += [
                {"role": "assistant", "content": raw},
                {"role": "user",
                 "content": f"Your answer was invalid: {last_error}\nReturn corrected JSON only."},
            ]
    raise StructuredOutputError(f"Model failed to produce valid output: {last_error}")