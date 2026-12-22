# Prompt Regression Kit

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Tests](https://img.shields.io/badge/tests-16%20passing-brightgreen) ![CI](https://img.shields.io/badge/CI-ready-teal)

**Test prompts like code. Catch regressions before users do.**

You changed one line in a prompt. Refund answers broke, JSON shape changed, safety refusal disappeared. Nobody noticed until users did. Prompt Regression Kit gives prompts the same protection code gets: versioned test suites, deterministic scorers, baseline snapshots and a CI gate that fails the build when quality drops.

![Demo](assets/demo.gif)
![Dashboard](assets/dashboard.svg)

## Quickstart (30 seconds, no API key)

```bash
git clone https://github.com/faryal-anum/prompt-regression-kit
cd prompt-regression-kit
PYTHONPATH=src python -m prompt_regression run examples/suite.json --mock-map examples/mock-map.json
```

Output: score, pass/fail per case, failed checks, latency, plus JSON and HTML reports.

## Install

```bash
pip install -e .
prompt-regression init
prompt-regression run prompt-suite.json --html report.html
```

## Use your real model

```bash
export OPENAI_API_KEY=your_key
prompt-regression run prompt-suite.json --provider openai --model gpt-4o-mini
```

Works with OpenAI-compatible endpoints. Or plug in any Python callable:

```python
from prompt_regression import Suite, run_suite
report = run_suite(Suite.load("prompt-suite.json"), lambda prompt: my_llm(prompt))
print(report["score"])
```

## Regression gate for CI

```bash
prompt-regression run suite.json --out current.json
prompt-regression compare baseline.json current.json --max-drop 0.02
# exit code 1 if quality dropped more than 2 percent
```

## Scorers
Exact, contains, not-contains, regex, JSON keys, numeric tolerance, token overlap, max words. Weighted cases and tags included.

## Why star this?
If you ship LLM features, this is the missing test layer between "prompt looked fine in chat" and production. Small, dependency-free, offline-testable, CI-ready.

## Contributing
New scorer ideas welcome. Every scorer needs a test. See CONTRIBUTING.md.

MIT License. Built by Faryal Anum, Software Engineer and Graphic Designer.
