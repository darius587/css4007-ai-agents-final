# Semester Week 10 Progress Report

## Completed Work

During Week 10, I focused on planning and designing my final AI project.

I selected **AI Travel Planner Agent** as my project topic and chose **Level A — Advanced**.

I defined the main problem, target users, expected functionality, and technical requirements.

I designed an autonomous agent architecture using Python, LangGraph, and OpenRouter API.

I also planned four tools for the agent:

1. `search_places()` — Find tourist attractions.
2. `get_weather()` — Check weather forecasts.
3. `estimate_cost()` — Calculate travel expenses.
4. `optimize_itinerary()` — Create a daily travel plan.

I described the agent workflow, state management, execution limits, guardrails, and evaluation plan.

I prepared the project proposal in `reports/proposal.md`.

## Important Commits

The planned Week 10 Git commit is:

`Complete Week 10 Level A project proposal`

This commit will include the completed `reports/proposal.md` file.

The actual commit hash will be added after committing the changes to GitHub.

## Current Functionality

The project is currently in the planning and design stage.

The architecture and proposed functions have been defined, but the AI agent has not yet been implemented.

The planned application will accept natural language travel requests, select tools, retrieve travel information, calculate estimated expenses, and generate personalized itineraries.

The first working prototype will be developed during Week 11.

## Problems Encountered

The main challenge was selecting a project that satisfies the advanced Level A requirements.

A simple travel recommendation chatbot would not be enough because Level A requires autonomous multi-step execution, state management, and guardrails.

Another challenge was designing a system that combines LLM reasoning with external APIs while handling errors and incomplete information.

## Solutions

I selected a stateful agent architecture using LangGraph.

I planned to separate the application into independent tools for places, weather, budget calculations, and itinerary optimization.

I also defined execution limits, input validation, and error-handling mechanisms.

To demonstrate autonomy, the agent will evaluate intermediate results and revise travel plans when budget or weather constraints are not satisfied.

## What I Learned

During Week 10, I learned how to plan an AI agent project and define its main components.

I learned the difference between a basic LLM chatbot and an autonomous AI agent.

I also learned why state management, tool calling, guardrails, and automated testing are important for reliable AI applications.

I gained experience designing a multi-step workflow and preparing a structured project proposal.

## Next Week

During Week 11, I plan to:

1. Set up the Python development environment.
2. Install the required libraries.
3. Configure the OpenRouter API.
4. Connect a real LLM to the application.
5. Create the first Python CLI interface.
6. Implement basic error handling.
7. Test the first LLM request.
8. Commit the initial working prototype to GitHub.

The main goal for Week 11 is to create a working Python application that communicates with an LLM through OpenRouter.