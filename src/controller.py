"""Pareto-regret routing and deterministic JSONL decision receipts."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from typing import Any


TOPOLOGIES = (
    "deterministic",
    "single_agent",
    "fixed_multi_agent",
    "adaptive_pareto_regret",
)


@dataclass(frozen=True)
class RoutingReceipt:
    task_id: str
    baseline: str
    selected_topology: str
    regret_score: float
    estimated_cost_usd: float
    budget_remaining_usd: float
    concurrency: int
    timeout_rate: float
    receipt_sha256: str


def estimate_topology_cost_usd(topology: str, complexity: float, ambiguity: float) -> float:
    """Return synthetic per-task cost estimates for routing comparisons."""
    load_factor = 1.0 + 0.6 * complexity + 0.4 * ambiguity
    base_costs = {
        "deterministic": 0.002,
        "single_agent": 0.025 * load_factor,
        "fixed_multi_agent": 0.095 * load_factor,
    }
    if topology not in base_costs:
        raise ValueError(f"Unsupported execution topology: {topology}")
    return round(base_costs[topology], 6)


def compute_pareto_regret(
    complexity: float,
    ambiguity: float,
    policy_risk: float,
    budget_remaining_usd: float,
    concurrency: int,
    timeout_rate: float,
) -> tuple[str, float]:
    """Select B1/B2/B3 using a bounded value-of-information vs. cost trade-off."""
    risk_signal = 0.45 * complexity + 0.35 * ambiguity + 0.20 * policy_risk
    stress_penalty = 0.25 * min(concurrency / 50.0, 1.0) + 0.35 * min(timeout_rate / 0.20, 1.0)

    if complexity <= 0.30 and ambiguity <= 0.20 and policy_risk <= 0.25 and not timeout_rate:
        regret = round(max(0.0, risk_signal - 0.10), 4)
        return "deterministic", regret

    multi_cost = estimate_topology_cost_usd("fixed_multi_agent", complexity, ambiguity)
    can_afford_multi = budget_remaining_usd >= multi_cost * 4.0 and stress_penalty < 0.45

    if risk_signal >= 0.65 and can_afford_multi:
        regret = round(max(0.0, 1.0 - risk_signal + stress_penalty * 0.2), 4)
        return "fixed_multi_agent", regret

    regret = round(abs(0.5 - risk_signal) + stress_penalty * 0.15, 4)
    return "single_agent", regret


def build_receipt(
    task: dict[str, Any],
    baseline: str,
    budget_remaining_usd: float,
    concurrency: int,
    timeout_rate: float,
) -> RoutingReceipt:
    complexity = float(task["complexity"])
    ambiguity = float(task["ambiguity"])
    policy_risk = float(task["policy_risk"])

    if baseline == "deterministic":
        selected = "deterministic"
        regret = 0.0
    elif baseline == "single_agent":
        selected = "single_agent"
        regret = round(max(0.0, complexity - 0.5), 4)
    elif baseline == "fixed_multi_agent":
        selected = "fixed_multi_agent"
        regret = round(max(0.0, 0.5 - complexity), 4)
    elif baseline == "adaptive_pareto_regret":
        selected, regret = compute_pareto_regret(
            complexity=complexity,
            ambiguity=ambiguity,
            policy_risk=policy_risk,
            budget_remaining_usd=budget_remaining_usd,
            concurrency=concurrency,
            timeout_rate=timeout_rate,
        )
    else:
        raise ValueError(f"Unknown baseline: {baseline}")

    est_cost = estimate_topology_cost_usd(selected, complexity, ambiguity)
    payload = {
        "task_id": task["id"],
        "baseline": baseline,
        "selected_topology": selected,
        "regret_score": regret,
        "estimated_cost_usd": est_cost,
        "budget_remaining_usd": round(budget_remaining_usd, 6),
        "concurrency": concurrency,
        "timeout_rate": timeout_rate,
    }
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
    return RoutingReceipt(receipt_sha256=digest, **payload)


def receipt_to_json(receipt: RoutingReceipt) -> str:
    return json.dumps(asdict(receipt), sort_keys=True)
