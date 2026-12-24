# pareto-agentic-ops-cost-bench

[![CI](https://github.com/saisravan909/pareto-agentic-ops-cost-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/saisravan909/pareto-agentic-ops-cost-bench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg)](https://www.python.org/)
[![Environment: Synthetic Only](https://img.shields.io/badge/Environment-Synthetic%20Only-087B79.svg)](#scope-and-integrity)
[![IEEEtran](https://img.shields.io/badge/Paper-IEEE%20Double%20Column-15243F.svg)](paper/main.tex)

Reproducible synthetic benchmark and Pareto-regret orchestration framework for evaluating cost, latency, reliability, and security trade-offs in cloud infrastructure agentic workflows.

## Overview

Imagine a hospital triage desk. You do not send a patient with a simple paper cut straight to a team of five surgeons; a nurse handles it in minutes at minimal cost. You call in a specialist team only when symptoms are complex, ambiguous, or high risk.

Automated cloud operations work the same way. Always running a team of AI agents for routine checks wastes budget, slows down responses, and creates more ways for things to go wrong. This benchmark tests an **adaptive router** that picks the simplest, safest path for each task and only calls in extra AI agents when the expected improvement in verified accuracy justifies the added time and cost.

## Architecture Overview

```mermaid
flowchart TB
    A[Synthetic Cloud Request<br/>Config drift, capacity check, or fault triage] --> B[Adaptive Pareto-Regret Controller<br/>Evaluates complexity, ambiguity, risk, budget, and load]
    B -->|Structured and clear| C1[Path A: Deterministic Script<br/>Fast, zero token cost]
    B -->|Moderate or bounded| C2[Path B: Single AI Agent<br/>One tool-using investigator]
    B -->|Complex and within budget| C3[Path C: Multi-Agent Team<br/>Specialist coordination]
    C1 --> D[Independent Policy and Evidence Validator<br/>Tool allowlists, schema checks, bounded retries]
    C2 --> D
    C3 --> D
    D --> E[Verified Outcome and JSONL Decision Receipt<br/>Correctness, p95 latency, tokens, cost, recovery]
```
## Decision Flow (Pareto-Regret Routing)

```mermaid
flowchart LR
S[Incoming Task] --> Q1{Known policy<br/>and clear evidence?}
    Q1 -->|Yes| P1[Run Path A:<br/>Deterministic Script]
    Q1 -->|No| Q2{High complexity<br/>or ambiguity?}
    Q2 -->|No| P2[Run Path B:<br/>Single AI Agent]
    Q2 -->|Yes| Q3{Budget available<br/>and load under cap?}
    Q3 -->|Yes| P3[Run Path C:<br/>Multi-Agent Team]
    Q3 -->|No| P2
    P1 --> V[Independent Validator<br/>and Oracle Check]
    P2 --> V
    P3 --> V
    V --> R[Emit Receipt<br/>and Update Metrics]
```
## What This Benchmark Compares

| Topology | Description | Everyday Analogy | Role in Study |
| --- | --- | --- | --- |
| **B1: Deterministic Automation** | Scripted policy and validation checks | Automated checklist | Measures the fast, zero-AI baseline |
| **B2: Single AI Agent** | One tool-using investigator | Single generalist | Controls for basic AI cost and speed |
| **B3: Fixed Multi-Agent** | Preset specialist coordination workflow | Full committee every time | Captures coordination and messaging overhead |
| **B4: Adaptive Controller** | Selective Pareto-regret routing across B1-B3 | Triage desk | Tests whether workload-aware selection pays off |
