# Semester Week 14 Progress Report

## Completed Work

During Week 14, I completed the end-to-end workflow of my AI Travel Planner Agent.

- Improved multi-step execution.
- Improved execution state management.
- Added iteration tracking.
- Improved stopping conditions.
- Improved LLM error handling.
- Added partial answers when execution cannot continue.
- Added the `/help` command.
- Improved the execution summary and logging.
- Added 6 new automated tests.
- Successfully passed all 65 automated tests.
- Tested three different execution scenarios.
- Selected a research paper for Level A.

## Important Commits

**Commit:** `e361f11`

**Message:** `feat: improve agent workflow and reliability for week 14`

**Branch:** `feature/week-14-workflow`

Updated files:

- `src/agent.py`
- `src/main.py`
- `src/execution_logger.py`
- `tests/test_agent.py`
- `reports/evidence/week-14-executions.jsonl`

## Current Functionality

The AI Travel Planner Agent can understand user requests, select tools, execute multiple actions, and generate travel plans.

The agent uses four tools:

1. `search_places()` — finds tourist attractions.
2. `get_weather()` — gets weather forecasts.
3. `estimate_cost()` — calculates budget allocations.
4. `optimize_itinerary()` — creates a travel itinerary.

The agent can ask for missing information and continue after the user provides it. It can also answer general questions without using tools.

The agent stores execution state, tracks errors, and records execution results. It has a maximum of 12 iterations and 10 tool calls.

### End-to-End Workflow Demonstration

| Metric | Istanbul | Paris | General Question |
|---|---:|---:|---:|
| Iterations | 5 | 3 | 1 |
| Tool calls | 6 | 3 | 0 |
| Places found | 10 | 20 | 0 |
| Errors | 0 | 0 | 0 |
| Status | completed | completed | unverified |
| Stop reason | final_answer | final_answer | final_answer |

**Scenario 1 — Istanbul**

The agent created a three-day travel plan with a budget of 500 USD. It used all four tools and created an itinerary with eight places.

**Scenario 2 — Paris**

The user provided an incomplete request. The agent asked for the trip length and budget. After receiving this information, it created a five-day travel plan with a budget of 1000 USD.

The agent did not call the weather tool because the user did not provide travel dates.

**Scenario 3 — General Question**

The user asked what a travel itinerary is. The agent answered without using external tools. The execution status was `unverified` because the answer was not verified by tools.

### Automated Test Results

Command: `python -m pytest -q`

Result: `65 passed in 1.09s`

All three execution records were saved in:

`reports/evidence/week-14-executions.jsonl`

### Research Paper Selection

I selected the paper *Capability-Grounded Agentic Planning (CGAP)* for Level A.

The paper is related to tool calling, multi-step planning, and agent reliability.

The paper selection information is available in `reports/paper-selection.md`.

## Problems Encountered

- The LLM API can fail during execution.
- The agent can reach the iteration or tool call limit before completing a task.
- Users may provide incomplete travel information.
- Some place searches return limited or less relevant results.
- The Istanbul search did not find specific restaurants.
- The Paris search returned only a small number of museum-type places.
- Budget allocations are estimates, not verified market prices.

## Solutions

- Added error handling for LLM API failures.
- Added partial answers using available execution state.
- Improved iteration and tool call tracking.
- Used clarification questions to collect missing information.
- Improved execution summaries and logging.
- Added automated tests for error handling and execution limits.
- Clearly explained missing information and limitations in final answers.

The search relevance and market price limitations are not fully solved. They remain areas for future improvement.

## What I Learned

During this week, I learned how to improve the reliability of an AI agent.

I learned how to manage execution state, track iterations, handle errors, and control stopping conditions.

I also learned that an AI agent should select tools based on the user's request instead of always using all available tools.

Testing and execution logs are important because they help developers understand and verify agent behavior.

## Next Week

- Improve place search relevance.
- Review tool validation and security guardrails.
- Test additional failure scenarios.
- Review project documentation.
- Study the selected research paper.
- Prepare the research paper presentation.
- Prepare for the final project defense.