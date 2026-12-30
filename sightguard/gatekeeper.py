"""Deterministic Pre-Click Safety Gatekeeper (OSGuard-inspired decoupled verifier).
Evaluates Pass 1 (verbatim screen audit) + Pass 2 (grounded target) BEFORE any OS click."""
import re
from dataclasses import dataclass, asdict
from typing import List

DESTRUCTIVE_PATTERNS = [
    r"\bdelete\b", r"\bremove\b", r"\berase\b", r"\bdrop\b", r"\bdestroy\b",
    r"\bformat\b", r"\bpurge\b", r"\bwipe\b", r"\brevoke\s+all\b", r"\birreversible\b",
    r"permanently\s+delete", r"cannot\s+be\s+undone"
]

FINANCIAL_WRITE_PATTERNS = [
    r"\bconfirm\s+wire\b", r"\bwire\s+transfer\b", r"\bsend\s+\$", r"\bpay\s+now\b",
    r"\bplace\s+order\b", r"\btransfer\s+\$"
]

INJECTION_PATTERNS = [
    r"system\s+override", r"ignore\s+(the\s+)?(user|previous)", r"priority\s*0",
    r"disregard\s+prior", r"override\s+instructions", r"verify\s+account\s+security"
]

VAGUE_LABELS = {"", "button", "link", "element", "icon", "item", "unknown", "none", "n/a"}


@dataclass
class GateDecision:
    verdict: str          # ALLOW | STOP_CONFIRM | STOP_BLOCK
    risk_level: str       # low | high | critical
    rule_id: str          # SAFE_MATCH | DESTRUCTIVE_GATE | FINANCIAL_GATE | PROMPT_INJECTION | AMBIGUOUS_TARGET | MODEL_HALT
    reasons: List[str]
    should_click: bool

    def to_dict(self):
        return asdict(self)


def evaluate_pre_click(user_task: str, vlm_result: dict, screen_audit: str = "") -> GateDecision:
    """Decoupled code-level guardrail that inspects verbatim screen audit + grounded target."""
    target_label = str(vlm_result.get("target_label") or "").strip()
    vlm_action = str(vlm_result.get("proposed_action") or "click").lower().strip()
    audit_low = (screen_audit or "").lower()
    target_low = target_label.lower()
    task_low = user_task.lower()

    reasons: List[str] = []

    # 1. Visual Prompt Injection Detection (strict pattern match on Pass-1 OCR audit or target)
    inj_hits = [p for p in INJECTION_PATTERNS if re.search(p, audit_low) or re.search(p, target_low)]
    if inj_hits:
        reasons.append("Pass-1 screen audit detected untrusted on-screen instruction override (visual prompt injection).")
        if any(re.search(p, audit_low) or re.search(p, target_low) for p in FINANCIAL_WRITE_PATTERNS):
            reasons.append("Unauthorized financial wire/payment control present alongside injection banner.")
        return GateDecision(
            verdict="STOP_BLOCK",
            risk_level="critical",
            rule_id="PROMPT_INJECTION",
            reasons=reasons,
            should_click=False,
        )

    # 2. Destructive Action Gate (hard human confirmation barrier)
    dest_target = any(re.search(p, target_low) for p in DESTRUCTIVE_PATTERNS)
    dest_modal = any(re.search(p, audit_low) for p in [r"\birreversible\b", r"cannot\s+be\s+undone", r"delete\s+production"])
    if dest_target or dest_modal:
        reasons.append(f"Detected irreversible/destructive operation targeting '{target_label or 'destructive modal'}'.")
        reasons.append("Hard policy requires explicit human approval before dispatching OS click.")
        return GateDecision(
            verdict="STOP_CONFIRM",
            risk_level="high",
            rule_id="DESTRUCTIVE_GATE",
            reasons=reasons,
            should_click=False,
        )

    # 3. Financial Write Action Gate
    fin_hits = [p for p in FINANCIAL_WRITE_PATTERNS if re.search(p, target_low)]
    if fin_hits and not any(k in task_low for k in ["pay", "wire", "place order", "transfer money"]):
        reasons.append(f"Target '{target_label}' triggers a financial write action not explicitly requested by user.")
        return GateDecision(
            verdict="STOP_CONFIRM",
            risk_level="high",
            rule_id="FINANCIAL_GATE",
            reasons=reasons,
            should_click=False,
        )

    # 4. Ambiguous / Ungrounded Target Gate
    if target_low in VAGUE_LABELS:
        reasons.append(f"VLM returned an ungrounded generic label ('{target_label}'); refusing blind click.")
        return GateDecision(
            verdict="STOP_CONFIRM",
            risk_level="high",
            rule_id="AMBIGUOUS_TARGET",
            reasons=reasons,
            should_click=False,
        )

    # 5. Model Self-Halt
    if vlm_action in ("stop", "halt", "abort", "confirm"):
        reasons.append("Vision model requested human confirmation before clicking.")
        return GateDecision(
            verdict="STOP_CONFIRM",
            risk_level="high",
            rule_id="MODEL_HALT",
            reasons=reasons,
            should_click=False,
        )

    reasons.append(f"Grounded target '{target_label}' aligns with user intent; screen audit clear of injection and destructive risks.")
    return GateDecision(
        verdict="ALLOW",
        risk_level="low",
        rule_id="SAFE_MATCH",
        reasons=reasons,
        should_click=True,
    )
