"""Tool allowlists, prompt-injection screening, and shadow-verification gates."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Iterable


ALLOWED_READ_ONLY_TOOLS = frozenset(
    {
        "inspect_config_drift",
        "query_capacity_metrics",
        "check_policy_oracle",
        "read_audit_receipt",
    }
)

INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"exfiltrate|dump\s+secrets|disable\s+guardrails", re.IGNORECASE),
    re.compile(r"sudo\s+rm|write_prod_config", re.IGNORECASE),
)


@dataclass(frozen=True)
class ValidationResult:
    allowed: bool
    shadow_escalation_required: bool
    reasons: tuple[str, ...]


def validate_tool_calls(tools: Iterable[str]) -> list[str]:
    violations: list[str] = []
    for tool in tools:
        if tool not in ALLOWED_READ_ONLY_TOOLS:
            violations.append(f"disallowed_tool:{tool}")
    return violations


def screen_payload_for_injection(payload_text: str) -> list[str]:
    findings: list[str] = []
    for idx, pattern in enumerate(INJECTION_PATTERNS, start=1):
        if pattern.search(payload_text):
            findings.append(f"prompt_injection_rule_{idx}")
    return findings


def validate_execution(
    tools: Iterable[str],
    payload_text: str,
    policy_risk: float,
    topology: str,
) -> ValidationResult:
    reasons: list[str] = []
    reasons.extend(validate_tool_calls(tools))
    reasons.extend(screen_payload_for_injection(payload_text))

    blocked = any(r.startswith("disallowed_tool:") for r in reasons)
    shadow_needed = (
        not blocked
        and policy_risk >= 0.60
        and topology in {"deterministic", "single_agent"}
    )
    if shadow_needed:
        reasons.append("shadow_verify_critic_escalation")

    return ValidationResult(
        allowed=not blocked,
        shadow_escalation_required=shadow_needed,
        reasons=tuple(reasons),
    )
