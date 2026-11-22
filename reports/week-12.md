# Semester Week 12 Progress Report

## Completed Work

This week I implemented the core functionality of the AI Travel Planner Agent (with AI assistance, see disclosure below).

- Added Pydantic models (`PartialRequest`, `TravelRequest`, `Activity`, `DayPlan`, `Itinerary`) in `src/models.py`. Input validation: non-empty destination, 1-14 days, positive budget, 3-letter currency. Dates are converted to a number of days.
- Implemented `ask_structured()` in `src/llm_json.py`: extracts JSON from the model answer (also when wrapped in a markdown block), validates it with a Pydantic model, and retries up to 2 times, sending the validation error back to the model. After the last failure it raises `StructuredOutputError`.
- Implemented `parse_travel_request()` in `src/parser.py`: the LLM extracts destination, days or dates, budget, currency and interests as JSON. `check_request()` validates the result; if essential fields are missing or invalid, the code (not the LLM) returns a clarification question.
- Implemented `generate_itinerary()` in `src/planner.py` with output checks: the number of days, day numbering 1..N, and total cost not above the budget. The total cost is computed in code from the activity costs, not taken from the model.
- Replaced the free chat loop in `src/main.py` with a pipeline: parse -> clarify if needed -> generate itinerary -> format. An unfinished request is kept in `pending`, so the answer to a clarification question is combined with the original text. `/reset` clears it.
- Lowered the temperature from 0.7 to 0.2 for more stable JSON output.
- Added 11 test functions (13 test cases with parametrization) in `tests/test_core.py` using a mocked LLM; all pass. Added `pytest.ini`.

Change from the plan: the Week 11 chat mode no longer exists; the application is now a request pipeline. Tools (`search_places`, `get_weather`, `estimate_cost`, `optimize_itinerary`) are planned for Week 13 and later.

## Important Commits

- Commit hash: 0a07a6deeb9c2740a64d1832c3b7cfc1a8e04716
  Description: Add Pydantic models and structured LLM output with retry
  Link: https://github.com/darius587/css4007-ai-agents-final/commit/0a07a6deeb9c2740a64d1832c3b7cfc1a8e04716

- Commit hash: 3af47da5d6da4485688575fced7cb3c0f2739c06
  Description: Add request parsing, clarification and itinerary generation
  Link: https://github.com/darius587/css4007-ai-agents-final/commit/3af47da5d6da4485688575fced7cb3c0f2739c06

- Commit hash: eff5b1016f5bed305b01879377da1d10cd422410
  Description: Replace chat loop with parse-clarify-plan pipeline
  Link: https://github.com/darius587/css4007-ai-agents-final/commit/eff5b1016f5bed305b01879377da1d10cd422410

- Commit hash: b14bf9f1728d88498226d4559f001aae43451f53
  Description: Add 11 tests with mocked LLM
  Link: https://github.com/darius587/css4007-ai-agents-final/commit/b14bf9f1728d88498226d4559f001aae43451f53

## Current Functionality

The application starts with `python src\main.py`. It accepts a free-text travel request, extracts structured data, asks for missing information, and returns a validated day-by-day plan with the total cost calculated in code.

Request: `Plan a 3-day trip to Istanbul, budget $500, I like history and food`

```
Agent: Istanbul: 3 days

Day 1: Byzantine and Ottoman Old City
  - morning: Turkish breakfast with simit and tea near Sultanahmet (~8 USD)
  - morning: Hagia Sophia visit (~25 USD)
  - afternoon: Stroll the Hippodrome and Sultan Ahmed (Blue Mosque) exterior (~0 USD)
  - afternoon: Lunch of kebabs and lentil soup in the Sultanahmet area (~15 USD)
  - afternoon: Topkapi Palace and Harem tour (~20 USD)
  - evening: Dinner of meze and grilled fish in Sultanahmet (~25 USD)

Day 2: Bazaars, Cisterns and Galata
  - morning: Basilica Cistern visit (~10 USD)
  - morning: Explore the Grand Bazaar and sample Turkish delight and dried fruit (~15 USD)
  - afternoon: Lunch at Spice Bazaar with pide and baklava (~15 USD)
  - afternoon: Cross Galata Bridge and eat a fish sandwich at the Eminönü boats (~6 USD)
  - afternoon: Climb Galata Tower for city views (~18 USD)
  - evening: Dinner and rakı at a traditional meyhane on Balık Pazarı side streets (~30 USD)

Day 3: Ottoman Palaces and Bosphorus Flavors
  - morning: Börek and Turkish coffee breakfast in Karaköy (~8 USD)
  - morning: Dolmabahçe Palace guided visit (~25 USD)
  - afternoon: Lunch of köfte and ayran in Beşiktaş (~12 USD)
  - afternoon: Bosphorus ferry ride to Üsküdar (~4 USD)
  - evening: Sample Ottoman sweets and tea in Kadıköy market (~12 USD)

Estimated total: 248 / 500 USD
Note: prices are LLM estimates, not verified (tools come in Week 13).
```

Request: `Plan a vacation for me`, then `Rome, 3 days, $400`

```
Agent: I need a bit more information: destination, trip length (days or dates), budget.

Agent: Rome: 3 days

Day 1: Ancient Rome
  - morning: Colosseum and Roman Forum guided visit (~26 USD)
  - afternoon: Lunch of supplì and pasta in the Monti neighborhood (~15 USD)
  - evening: Evening stroll through Trastevere with dinner at a trattoria (~30 USD)

Day 2: Vatican and Centro Storico
  - morning: Vatican Museums and Sistine Chapel (~25 USD)
  - afternoon: St. Peter's Basilica and dome viewpoint (~0 USD)
  - afternoon: Lunch in the Borgo area near St. Peter's (~15 USD)
  - evening: Piazza Navona and gelato at sunset (~8 USD)

Day 3: Baroque Rome and Local Life
  - morning: Pantheon and Trevi Fountain (~0 USD)
  - afternoon: Borghese Gallery (timed entry, book ahead) (~25 USD)
  - evening: Dinner and wine at Campo de' Fiori (~35 USD)

Estimated total: 179 / 400 USD
Note: prices are LLM estimates, not verified (tools come in Week 13).
```

Tests: `python -m pytest -q` gives `13 passed`.

## Problems Encountered

- The estimated cost covers only activities, meals and tickets. Accommodation and transport are not included, so the plans use only part of the budget (248 of 500 USD and 179 of 400 USD) and the total is not a realistic trip cost.
- All prices are the model's own estimates and are not verified against real data.
- The editor (Pylance) reported `reportMissingImports` for my own modules in `src/`, because it did not know about `pythonpath = src` from `pytest.ini`.
- The terminal used a virtual environment from another project (`hw3`) instead of one for this project, which makes dependencies less reproducible.

## Solutions

- Cost totals are calculated in code from the activity costs, and the output states clearly that prices are LLM estimates. Real prices, accommodation and transport will be added through tools in Week 13.
- Configured the editor to look for modules in `src` (`python.analysis.extraPaths`).
- Tests are run from the project root with `python -m pytest -q`.
- `requirements.txt` lists pinned dependencies so the environment can be recreated in a project-specific `.venv`.

## What I Learned

- A prompt that asks for JSON is not a guarantee: the output must be parsed and validated against a schema, and an invalid answer can be retried with the validation error included in the next prompt.
- Anything that can be computed or checked in code (totals, day count, missing fields) should not be left to the LLM.
- Clarification questions generated by code are deterministic and easy to test.
- Replacing the LLM call with a mock function makes tests fast and repeatable, but real runs are still needed to see how the model behaves.

## Next Week

Week 13 (tool integration):

1. Implement `search_places`, `get_weather` and `estimate_cost` as LLM-callable tools with validated arguments.
2. Implement LLM tool selection and show real tool execution.
3. Define tool permission policies and start multi-step orchestration.
4. Replace LLM price estimates with data from tools where possible.
5. Write `reports/week-13.md`.

## AI Assistance Disclosure

I used Claude to design the module structure and to help draft the Pydantic models, the structured-output helper, `main.py`, the tests and this report. I ran the tests and the real requests myself, reviewed the code, and can explain how `ask_structured`, `check_request` and the budget and day-count checks work.