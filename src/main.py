
from typing import Literal

from openai import (
    OpenAI,
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    RateLimitError,
)

from pydantic import BaseModel

from config import Settings, get_settings
from llm_json import StructuredOutputError, ask_structured
from parser import parse_travel_request, check_request
from agent import run_agent, AgentState
from execution_logger import save_execution


EXIT_COMMANDS = {
    "exit",
    "quit",
    "/exit",
    "/quit",
}


class RequestIntent(BaseModel):
    intent: Literal["travel_plan", "general"]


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
        raise RuntimeError("Empty LLM response.")

    content = response.choices[0].message.content

    if not content:
        raise RuntimeError("Empty LLM content.")

    return content


def classify_request(complete, text: str) -> str:

    messages = [
        {
            "role": "system",
            "content": (
                "Classify the user's request. "
                "Use travel_plan when the user wants "
                "to create a personalized travel itinerary "
                "or plan a trip. "
                "Use general for other questions, "
                "including general travel information. "
                "Return only a JSON object with "
                "the field intent. "
                "Allowed values: travel_plan, general."
            ),
        },
        {
            "role": "user",
            "content": text,
        },
    ]

    result = ask_structured(
        complete,
        messages,
        RequestIntent,
    )

    return result.intent


def explain_error(error: Exception) -> str:

    if isinstance(error, AuthenticationError):
        return "Authentication failed. Check your API key."

    if isinstance(error, RateLimitError):
        return "API rate limit reached. Try again later."

    if isinstance(error, APITimeoutError):
        return "The LLM request timed out."

    if isinstance(error, APIConnectionError):
        return "Unable to connect to the LLM provider."

    if isinstance(error, APIStatusError):
        return f"API error: HTTP {error.status_code}"

    return f"Unexpected error: {type(error).__name__}"


def print_execution_summary(state: AgentState) -> None:

    print("\n" + "=" * 50)
    print("AGENT EXECUTION SUMMARY")
    print("=" * 50)

    print(f"Status: {state.status}")
    print(f"Iterations: {state.iterations}")
    print(f"Tool calls: {state.tool_calls}")
    print(f"Places found: {len(state.places)}")
    print(f"Errors: {len(state.errors)}")

    print(
        f"Itinerary attempts: "
        f"{state.itinerary_revisions}"
    )

    print(f"Stop reason: {state.stop_reason}")

    if state.actions:

        print("\nTool execution history:")

        for action in state.actions:

            print(
                f"  {action['call']}. "
                f"{action['tool']} "
                f"-> {action['outcome']}"
            )

            if action.get("error_type"):

                print(
                    f"     Error: "
                    f"{action['error_type']}"
                )

    print("=" * 50)


def print_help() -> None:

    print("\n" + "=" * 50)
    print("AI TRAVEL PLANNER - HELP")
    print("=" * 50)

    print("\nRequired information:")
    print("  - Destination")
    print("  - Number of days")
    print("  - Budget and currency")

    print("\nOptional information:")
    print("  - Travel dates")
    print("  - Interests")

    print("\nAvailable tools:")
    print("  1. Search places")
    print("  2. Get weather")
    print("  3. Estimate cost")
    print("  4. Optimize itinerary")

    print("\nExample requests:")
    print("  Plan a 3-day trip to Istanbul for 500 USD.")
    print("  Plan a 5-day trip to Almaty for 200000 KZT.")
    print("  What is an itinerary?")

    print("\nAvailable commands:")
    print("  /help  - Show help")
    print("  /reset - Reset conversation")
    print("  exit   - Close the application")

    print("=" * 50)


def main() -> None:

    try:

        settings = get_settings()
        client = build_client(settings)

    except Exception as error:

        print(
            f"Configuration error: "
            f"{type(error).__name__}"
        )

        return

    def complete(messages: list[dict]) -> str:

        return ask_llm(
            client,
            settings,
            messages,
        )

    pending = ""

    print("=" * 50)
    print("AI TRAVEL PLANNER AGENT")
    print("=" * 50)

    print(f"Model: {settings.model}")

    print("\nAvailable tools:")
    print("  1. Search Places")
    print("  2. Get Weather")
    print("  3. Estimate Cost")
    print("  4. Optimize Itinerary")

    print("\nExample:")

    print(
        "Plan a 3-day trip to Istanbul "
        "with a budget of 500 USD."
    )

    print("\nCommands: /help, /reset, exit")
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

        if user_input.lower() == "/help":

            print_help()
            continue

        if user_input.lower() == "/reset":

            pending = ""

            print("Conversation reset.")
            continue

        if len(user_input) > 5000:

            print("Your message is too long.")
            continue

        text = f"{pending} {user_input}".strip()

        if len(text) > 10000:

            pending = ""

            print(
                "Request is too long. "
                "Please start again."
            )

            continue

        try:

            if pending:

                intent = "travel_plan"

            else:

                intent = classify_request(
                    complete,
                    text,
                )

            request = None

            if intent == "travel_plan":

                partial = parse_travel_request(
                    complete,
                    text,
                )

                request, question = check_request(
                    partial
                )

                if question:

                    pending = text

                    print(f"\nAgent: {question}")
                    continue

                if request is None:

                    print("Invalid travel request.")

                    pending = ""
                    continue

            pending = ""

            answer, state = run_agent(
                client=client,
                settings=settings,
                user_text=text,
                request=request,
            )

            print(f"\nAgent:\n{answer}")

            print_execution_summary(state)

            # Save the execution log.
            try:

                execution_id = save_execution(
                    state=state,
                    model=settings.model,
                )

                print(
                    f"[Log] Execution saved: "
                    f"{execution_id}"
                )

            except Exception as log_error:

                print(
                    f"[Log] Unable to save execution: "
                    f"{type(log_error).__name__}"
                )

        except StructuredOutputError:

            pending = ""

            print(
                "\nAgent: Unable to understand "
                "the request. Please try again."
            )

        except Exception as error:

            print(
                f"\nAgent: {explain_error(error)}"
            )


if __name__ == "__main__":
    main()