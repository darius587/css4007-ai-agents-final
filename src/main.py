from datetime import date

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from config import Settings, get_settings

EXIT_COMMANDS = {"exit", "quit", "/exit", "/quit"}


def build_system_prompt() -> str:
    return (
        "You are an AI Travel Planner. "
        f"Today's date is {date.today().isoformat()}. "
        "Help users plan trips: activities, daily schedules and budgets. "
        "Clearly state when information is estimated or has not been verified."
    )


def build_client(settings: Settings) -> OpenAI:
    return OpenAI(
        api_key=settings.api_key,
        base_url=settings.base_url,
        timeout=settings.timeout,
        max_retries=settings.max_retries,
    )


def ask_llm(client: OpenAI, settings: Settings, messages: list[dict]) -> str:
    response = client.chat.completions.create(
        model=settings.model,
        messages=messages,
        temperature=0.7,
    )
    if not response.choices:
        raise RuntimeError("The model returned no choices.")
    return response.choices[0].message.content or ""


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
    system_message = {"role": "system", "content": build_system_prompt()}
    history: list[dict] = []

    print("=" * 50)
    print("AI TRAVEL PLANNER AGENT")
    print(f"Model: {settings.model}")
    print("Type 'exit' to quit, '/reset' to start a new conversation.")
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
            history.clear()
            print("Conversation reset.")
            continue

        history.append({"role": "user", "content": user_input})
        try:
            answer = ask_llm(client, settings, [system_message, *history])
        except Exception as error:
            history.pop()
            print(f"\n[Error] {explain_error(error)}")
            continue

        if not answer:
            history.pop()
            print("\n[Error] The model returned an empty response.")
            continue

        history.append({"role": "assistant", "content": answer})
        print(f"\nAgent: {answer}")


if __name__ == "__main__":
    main()