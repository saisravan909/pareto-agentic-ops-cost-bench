# pareto-agentic-ops-cost-bench

[![CI](https://github.com/saisravan909/pareto-agentic-ops-cost-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/saisravan909/pareto-agentic-ops-cost-bench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg)](https://www.python.org/)
[![Environment: Synthetic Only](https://img.shields.io/badge/Environment-Synthetic%20Only-087B79.svg)](#scope-and-integrity)
[![IEEEtran](https://img.shields.io/badge/Paper-IEEE%20Double%20Column-15243F.svg)](paper/main.tex)

Reproducible synthetic benchmark and Pareto-regret orchestration framework for evaluating cost, latency, reliability, and security trade-offs in cloud infrastructure agentic workflows.

## Plain-Language Overview

Imagine a hospital triage desk. You do not send a patient with a simple paper cut straight to a team of five surgeons—a nurse handles it in minutes at minimal cost. You only call in a specialist team when the symptoms are complex, ambiguous, or high risk.

Automated cloud operations work the same way. Always running a team of AI agents for routine checks wastes budget, slows down responses, and creates more ways for things to go wrong. This benchmark tests an **adaptive router** that picks the simplest, safest path for each task and only calls in extra AI agents when the expected improvement in verified accuracy justifies the added time and cost.

## Architecture Overview

```mermaid
flowchart TB
    A[Synthetic Cloud Request<br/>Config drift, capacity check, or fault triage] --> B[Adaptive Pareto-Regret Controller<br/>Evaluates complexity, ambiguity, risk, budget, and load]
    B -->|Structured & clear| C1[Path A: Deterministic Script<br/>Fast, zero token cost]
    B -->|Moderate or bounded| C2[Path B: Single AI Agent<br/>One tool-using investigator]
    B -->|Complex & within budget| C3[Path C: Multi-Agent Team<br/>Specialist coordination]
    C1 --> D[Independent Policy & Evidence Validator<br/>Tool allowlists, schema checks, bounded retries]
    C2 --> D
    C3 --> D
    D --> E[Verified Outcome & JSONL Decision Receipt<br/>Correctness, p95 latency, tokens, cost, recovery]
