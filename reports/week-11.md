# Semester Week 11 Progress Report

## Completed Work

This week I completed the initial LLM integration for the AI Travel Planner Agent.

- Set up the Python virtual environment (`.venv`) and installed `openai` and `python-dotenv`.
- Implemented `src/config.py` (with AI assistance, see disclosure below): loads settings from environment variables (`LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`, `LLM_TIMEOUT`, `LLM_MAX_RETRIES`) and raises a clear error if the API key or model is missing.
- Implemented `src/main.py` (with AI assistance, see disclosure below): an interactive command-line chat (`You:` / `Agent:`) that sends requests to the LLM through the OpenRouter API and keeps the conversation history.
- Selected the model `anthropic/claude-haiku-5.5` (fast, low cost, supports tool calling, suitable for a multi-step agent loop with up to 10 tool calls per request).
- Updated `.env.example` and `.gitignore` (`.env` is excluded from Git) so no credentials are committed.
- Added `requirements.txt`.
- Ran a real request ("Plan a 3-day trip to Istanbul, budget $500, I like history and food") and received a complete plan from the model.

Change from the proposal: I use the official OpenAI Python SDK (with OpenRouter's `base_url`) instead of HTTPX for LLM calls. OpenRouter is OpenAI-compatible, and the SDK provides typed exceptions and built-in retries. HTTPX will still be used for the external APIs (Open-Meteo, Overpass) in Week 13.

## Important Commits

- Commit hash: e86e00e3df74f6ab718ca6f357764d2e0cac89f9
- Description: Add OpenRouter chat CLI with config and error handling
- Link: https://github.com/darius587/css4007-ai-agents-final/commit/e86e00e3df74f6ab718ca6f357764d2e0cac89f9

## Important Commits

- Commit hash: e86e00e3df74f6ab718ca6f357764d2e0cac89f9
- Description: Add OpenRouter chat CLI with config and error handling
- Link: https://github.com/darius587/css4007-ai-agents-final/commit/e86e00e3df74f6ab718ca6f357764d2e0cac89f9

- Commit hash: c922a8b64fed6c08ce4e5a3a0d38bd4b42cbd874
- Description: Add typed API error handling and separate LLM call function
- Link: https://github.com/darius587/css4007-ai-agents-final/commit/c922a8b64fed6c08ce4e5a3a0d38bd4b42cbd874

## Current Functionality

- The application starts with `python src\main.py` and prints the model name.
- The user can send free-text travel requests and receive an answer from the LLM.
- The conversation history is kept, so follow-up requests keep their context.
- Commands: `exit` / `quit` leave the program, `/reset` clears the conversation.
- The system prompt includes the current date, so relative dates such as "next week" can be interpreted later.
- Errors are handled by type: missing or invalid configuration, authentication failure, rate limit, timeout, connection problem, other API status errors, and empty model responses. A failed request is removed from the history so the conversation stays valid.

At this stage the application is a plain chatbot. It does not use tools, state, or planning yet.

## Problems Encountered

- A single broad `except Exception` makes different failures (wrong key, wrong model, no network) look the same to the user.
- A model response can have no `choices` or empty content, which would raise an `IndexError` or print nothing.
- A failed request leaves an unanswered user message in the history, which would create two consecutive `user` messages on the next call.
- In the test run, the model produced a plausible plan, but all prices were its own estimates from memory, and the budget table looked adjusted to match the $500 limit (for example, a "buffer" line that fills the remainder).
- My first commit accidentally deleted `.env.example` from the repository. I noticed it in the commit output, restored the file and amended the commit before pushing.

## Solutions

- Separate handling for OpenAI SDK exceptions (authentication, rate limit, timeout, connection, status). Subclasses are checked before parent classes.
- A check for empty `choices` and empty content.
- On a failed request, the last user message is removed from the history.
- Timeout, retry count, and base URL are configurable through environment variables.
- The LLM call is separated from the chat loop so it can be replaced by a mock in automated tests (Week 12 and later).
- The test output confirms why tools are needed: budget arithmetic and prices must come from `estimate_cost` and external data, not from the model's memory.

## What I Learned

- How an OpenAI-compatible API such as OpenRouter works: the client is the same, only `base_url`, key, and model name change.
- A chat request is stateless: the application must send the whole message history on every call.
- Secrets belong in environment variables; `.env` must be in `.gitignore` before the first commit, and `.env.example` documents the required variables.
- Different API failures need different handling, and exception order matters because of class inheritance.
- An LLM can write convincing but unverified numbers, so calculations and facts should be grounded in tools.

## Next Week

Week 12 (core functionality):

1. Implement `parse_travel_request()` that extracts destination, duration or dates, budget, currency, and interests as structured output.
2. Create Pydantic models and validate destination, duration (1-14 days), and budget.
3. Ask a clarification question when essential information is missing (for example, "Plan a vacation for me").
4. Implement basic itinerary generation from the parsed request.
5. Add the first pytest tests with a mocked LLM client.
6. Write `reports/week-12.md`.

## AI Assistance Disclosure

AI assistance disclosure: I used Claude to review the code, suggest error handling and structure improvements, and help draft this report. I ran, tested, and understood the code myself.