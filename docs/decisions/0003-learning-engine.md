# 0003: Learning from an append-only event log with simple, explainable rules

- **Date:** 2026-12-18. **Status:** accepted.
- **Context:** the owner asked for a mechanism that evaluates and learns from everything. LinkedIn samples are small and noisy.
- **Decision:** every draft, critique, verdict, result and source is an event in `learnings/events.jsonl`. `evaluate` uses medians (robust to one viral post), needs 3+ results on each side and a 20% gap, and states confidence by sample size. Feedback reasons repeated 3+ times become rule candidates that a person approves.
- **Alternatives:** a statistical model or a fine-tuned model (needs far more data than we will have for years); free-form "reflections" by the model (not checkable).
- **Consequences:** every lesson can be traced to its evidence and explained in one sentence. It can mistake correlation for cause; cards say so, and the planner schedules deliberate A/B comparisons to strengthen evidence.
