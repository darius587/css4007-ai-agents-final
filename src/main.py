from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from config import Settings, get_settings
from llm_json import StructuredOutputError
from parser import check_request, parse_travel_request
from planner import format_itinerary, generate_itinerary

EXIT_COMMANDS = {"exit", "quit", "/exit", "/quit"}


def build_client(settings: Settings) -> OpenAI:
    return OpenAI(
        api_key=settings.api_key,
        base_url=settings.base_url,
        timeout=settings.timeout,
        max_retries=settings.max_retries,
    )


def ask_llm(
    client: OpenAI,
    settings: Settings,
    messages: list[dict],
    temperature: float = 0.2,
) -> str:
    response = client.chat.completions.create(
        model=settings.model,
        messages=messages,
        temperature=temperature,
    )
    if not response.choices:
        raise RuntimeError("The model returned no choices.")
    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("The model returned an empty response.")
    return content


def explain_error(error: Exception) -> str:
    if isinstance(error, AuthenticationError):
        return "Authentication failed. Check LLM_API_KEY."
    if isinstance(error, RateLimitError):
        return "Rate limit or quota exceeded. Try again later."
    if isinstance(error, APITimeoutError):
        return "The request timed out. Try again."
    if isinstance(error, APIConnectionError):
        return "Cannot connect to the API. Check your internet connection."
    if isinstance(error, APIStatusError):
        return f"API error {error.status_code}. Check LLM_MODEL and your account."
    return f"Unexpected error: {type(error).__name__}: {error}"


def main() -> None:
    try:
        settings = get_settings()
    except ValueError as error:
        print(f"Configuration error: {error}")
        return

    client = build_client(settings)

    def complete(messages: list[dict]) -> str:
        return ask_llm(client, settings, messages)

    # Текст незавершённого запроса: ответ на уточняющий вопрос дополняет его.
    pending = ""

    print("=" * 50)
    print("AI TRAVEL PLANNER AGENT")
    print(f"Model: {settings.model}")
    print("Example: Plan a 3-day trip to Istanbul, budget $500, I like history and food")
    print("Type 'exit' to quit, '/reset' to start a new request.")
    print("=" * 50)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in EXIT_COMMANDS:
            print("Goodbye!")
            break
        if user_input.lower() == "/reset":
            pending = ""
            print("Request reset.")
            continue

        text = f"{pending} {user_input}".strip()
        try:
            partial = parse_travel_request(complete, text)
            request, question = check_request(partial)
            if question:
                pending = text
                print(f"\nAgent: {question}")
                continue
            pending = ""
            plan = generate_itinerary(complete, request)
        except StructuredOutputError as error:
            pending = ""
            print(f"\n[Error] {error}")
            continue
        except Exception as error:
            # Сетевая/API-ошибка: pending сохраняем, можно повторить ввод.
            print(f"\n[Error] {explain_error(error)}")
            continue

        print("\nAgent:", format_itinerary(plan, request))


if __name__ == "__main__":
    main()