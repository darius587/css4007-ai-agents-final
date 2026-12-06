# Research Paper Selection — Semester Week 14 (A level)

## Title

Capability-Grounded Agentic Planning (CGAP)

## Authors

- Shikha Shrestha
- William Yeoh
- Ning Zhang
- Yevgeniy Vorobeychik

## Original Public Release Date

29 October 2026

## Paper Link

https://arxiv.org/abs/2610.41040

## Relevance and Technical Contribution

This paper presents a method called Capability-Grounded Agentic Planning (CGAP). The method combines an LLM, a classical planner, and result verification. It helps AI agents select tools, plan actions in the correct order, and check their results.

I selected this paper because it is related to my AI Travel Planner Agent project. My project uses four tools, multi-step execution, state management, and error handling.

This research can help me understand how to improve agent planning and reliability in the future.

## Figure, Algorithm, or Experiment to Explain

I will explain the CGAP planning algorithm and its experimental results.

The algorithm works in several steps:

1. Understand the user's request.
2. Convert the request into planning goals.
3. Create a plan using available tools.
4. Execute the selected tools.
5. Verify the results.

The researchers evaluated CGAP on four benchmarks: ToolSandbox, ComplexFuncBench, BFCL multi-turn, and τ²-bench retail.

The results showed an improvement of up to 28.9 percentage points compared to a standard tool-calling agent.