from openai import OpenAI

from config import get_settings


def main():
    try:
        settings = get_settings()

        client = OpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=60.0,
            max_retries=2
        )
    except ValueError as error:
        print(f"Configuration error: {error}")
        return

    print("=" * 50)
    print("AI TRAVEL PLANNER AGENT")
    print("Type 'exit' to quit.")
    print("=" * 50)

    messages = [
        {
            "role": "system",
            "content": (
                "You are an AI Travel Planner. "
                "Help users plan trips. "
                "Suggest destinations, activities, "
                "daily schedules and budget estimates. "
                "Clearly state when information is estimated "
                "or has not been verified."
            )
        }
    ]

    while True:
        try:
            user_request = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_request:
            continue

        if user_request.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        messages.append({"role": "user", "content": user_request})

        try:
            response = client.chat.completions.create(
                model=settings.model,
                messages=messages,
                temperature=0.7
            )

            if not response.choices:
                raise RuntimeError("The model returned no choices.")

            answer = response.choices[0].message.content

            if not answer:
                messages.pop()
                print("\nAgent: The model returned an empty response.")
                continue

            messages.append({"role": "assistant", "content": answer})
            print(f"\nAgent: {answer}")

        except Exception as error:
            messages.pop()  # убираем вопрос, на который не получили ответ
            print(f"\nRequest failed: {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()