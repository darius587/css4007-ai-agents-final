# Semester Week 13 Progress Report

## Completed Work

- Implemented four travel planning tools:
  - `search_places` — searches for real attractions, museums, restaurants, and other places using Geoapify API.
  - `get_weather` — retrieves real weather forecasts using Open-Meteo API.
  - `estimate_cost` — calculates travel budget allocations.
  - `optimize_itinerary` — organizes places into a daily itinerary using geographic distances and the available activity budget.
- Created a centralized tool registry with Pydantic argument validation.
- Implemented an autonomous agent loop that allows the LLM to select and execute tools dynamically.
- Implemented explicit state management using the `AgentState` dataclass.
- Added error recovery and basic safety guardrails.
- Implemented execution limits: 10 tool calls, 12 iterations, and 3 itinerary optimization attempts.
- Integrated the autonomous agent into the existing CLI.
- Implemented persistent execution logging in JSONL format.
- Added 46 new automated tests.
- Tested the agent with real LLM requests and external APIs.
- Updated project dependencies, environment configuration, and `.gitignore`.

## Important Commits

| Commit SHA | Description |
|---|---|
| `81b0f8ce3b250ba8d4737f718cb809df958eccb3` | Implement travel planning tools and validated tool registry |
| `e36f15b065443a5c27a82a90aaf2c4585ac2c60a` | Integrate autonomous agent loop, state management and execution logging |
| `23a085b9b1a1bf60553c973df16f7cb8a7b74482` | Add 46 automated tests and real agent execution evidence |

## Current Functionality

The AI Travel Planner Agent can now create personalized travel itineraries using real external data and local calculation tools.

The agent uses Claude through OpenRouter as its LLM. It independently selects tools based on the user's request and previous tool results instead of following a hardcoded execution sequence.

The current agent can:

- Parse and validate travel requests.
- Ask clarification questions when required information is missing.
- Search for real places based on user interests.
- Retrieve weather forecasts when travel dates are available.
- Calculate budget allocations in different currencies.
- Generate multi-day itineraries.
- Accumulate results from multiple searches.
- Reject unauthorized tools and invalid arguments.
- Recover from incorrect tool arguments.
- Answer general questions without unnecessary tool calls.
- Save execution history and final state summaries.

### Real Execution Results

| Scenario | Tool Calls | Result |
|---|---:|---|
| Istanbul — 3 days, 500 USD | 4 | Completed using all four tools |
| Rome — 3 days, 600 EUR | 4 | Recovered from a budget error and completed with 598 EUR |
| General travel question | 0 | Answered without tools; unverified status |

Real execution evidence is available in:

`reports/evidence/week-13-executions.jsonl`

### Automated Testing

| Test Category | Passed |
|---|---:|
| Core Tests | 13 |
| Tool Tests | 27 |
| Agent Tests | 19 |
| **Total** | **59** |

Test command:

```bash
python -m pytest -q
```

Result:

```text
59 passed in 1.12s
```

All automated tests passed successfully. External API responses and LLM decisions were mocked where necessary. Real API integration was tested separately.

## Problems Encountered

- Overpass API returned HTTP errors and connection timeouts.
- Wikipedia API requests were blocked.
- Multiple place searches initially overwrote previous search results.
- The LLM sometimes generated incorrect place identifiers.
- Some budget calculations exceeded the user's maximum budget.
- Execution history was lost after closing the application.
- Search results sometimes included lesser-known places instead of popular attractions.
- During an Almaty travel planning request, the agent could not find suitable nature locations but still reported a completed status.
- The current budget model provides allocations rather than verified market prices.
- Food-related activities may overlap with the separate food budget.

## Solutions

- Replaced Overpass and Wikipedia with Geoapify Places API.
- Implemented cumulative state management to preserve results from multiple searches.
- Added duplicate removal using place identifiers.
- Implemented place verification and restored original place information from the agent state before optimization.
- Added budget validation and allowed the LLM to correct invalid calculations.
- Implemented a tool allowlist and Pydantic argument validation.
- Added execution limits to prevent infinite tool-calling loops.
- Implemented JSONL logging to preserve execution history.
- Added automated tests for tools, state management, error recovery, and safety mechanisms.
- Documented remaining limitations for future improvements.

Search relevance, interest coverage verification, budget category overlap, and independent final answer verification still require improvement.

## What I Learned

During this week, I learned how to build a tool-enabled autonomous AI agent in Python.

I learned how function calling allows an LLM to select tools, provide arguments, receive execution results, and decide what to do next.

I also improved my understanding of:

- External REST API integration.
- Pydantic validation.
- Explicit agent state management.
- Autonomous decision-making and error recovery.
- Haversine distance calculation.
- Greedy Nearest Neighbor algorithms.
- Execution limits and basic AI agent guardrails.
- Automated testing with pytest and mocked responses.
- Persistent execution logging.
- Secure API key management.

I learned that LLM-generated arguments and final answers cannot always be trusted. An autonomous agent needs deterministic validation, execution limits, and independent verification.

I used ChatGPT to assist with implementation, debugging, test development, and report preparation. I integrated the code, configured the APIs, executed real requests, ran the automated tests, and created Git commits in my local environment.

## Next Week

- Complete the end-to-end application and tool-calling workflow.
- Integrate LangGraph into the existing agent architecture.
- Improve multi-step autonomous execution.
- Extend explicit execution state management.
- Implement planning, replanning, and conditional workflow transitions.
- Improve tool error handling and recovery mechanisms.
- Define and improve stopping conditions.
- Simplify place identifiers passed to the LLM.
- Improve place search relevance and completion status verification.
- Improve application usability and reliability.
- Select and submit a recent research paper related to autonomous AI agents.
- Prepare an end-to-end workflow demonstration.
- Maintain existing functionality and ensure that all automated tests continue to pass.