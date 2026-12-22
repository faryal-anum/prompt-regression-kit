# Design
Prompt Regression Kit treats prompts as production code: versioned suites, deterministic checks, baseline snapshots and a CI gate. No API key is needed for the mock provider, so examples and tests run offline. Real providers plug in through a one-function callable or the OpenAI-compatible adapter.
## Why developers star tools like this
It solves a daily pain in 30 seconds: a prompt edit silently breaks refund answers, JSON shape or safety refusals. The kit makes that visible before merge.
## Architecture
Suite JSON -> provider callable -> deterministic scorers -> weighted score -> JSON/Markdown/HTML report -> baseline compare gate.
