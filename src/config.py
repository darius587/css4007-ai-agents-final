import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    api_key: str
    model: str
    base_url: str
    timeout: float
    max_retries: int


def get_settings() -> Settings:
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()

    if not api_key:
        raise ValueError("LLM_API_KEY is missing. Check your .env file.")
    if not model:
        raise ValueError("LLM_MODEL is missing. Check your .env file.")

    try:
        timeout = float(os.getenv("LLM_TIMEOUT", "60"))
        max_retries = int(os.getenv("LLM_MAX_RETRIES", "2"))
    except ValueError:
        raise ValueError(
            "LLM_TIMEOUT must be a number and LLM_MAX_RETRIES an integer."
        ) from None

    return Settings(
        api_key=api_key,
        model=model,
        base_url=os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1").strip(),
        timeout=timeout,
        max_retries=max_retries,
    )