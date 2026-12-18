"""Tool schemas and dispatcher."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from claims_intake.session import ClaimSession

CLAIM_TYPES = ["property_damage", "theft", "liability", "auto"]
SEVERITIES = ["low", "medium", "high"]


TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "lookup_policy",
        "description": "Look up the claimant's policy early in the intake process. Returns policy holder, coverage, deductible, and status. Do not invent policy information.",
        "input_schema": {
            "type": "object",
            "properties": {
                "policy_id": {"type": "string"}
            },
            "required": ["policy_id"],
        },
    },
    {
        "name": "record_claim_fact",
        "description": "Record one normalized claim fact, such as incident_date, location, items_lost, damage_description, or injury_description. Call once for each distinct fact.",
        "input_schema": {
            "type": "object",
            "properties": {
                "field": {"type": "string"},
                "value": {"type": "string"},
            },
            "required": ["field", "value"],
        },
    },
    {
        "name": "classify_claim",
        "description": "Classify the claim exactly once. Choose property_damage, theft, liability, or auto. Provide a confidence score from 0 to 1 and explain the evidence in rationale.",
        "input_schema": {
            "type": "object",
            "properties": {
                "claim_type": {"type": "string", "enum": CLAIM_TYPES},
                "confidence": {"type": "number"},
                "rationale": {"type": "string"},
            },
            "required": ["claim_type", "confidence", "rationale"],
        },
    },
    {
        "name": "assess_severity",
        "description": "Assess claim severity exactly once as low, medium, or high. Explain the basis using the known damage, financial impact, and any injuries.",
        "input_schema": {
            "type": "object",
            "properties": {
                "severity": {"type": "string", "enum": SEVERITIES},
                "rationale": {"type": "string"},
            },
            "required": ["severity", "rationale"],
        },
    },
    {
        "name": "request_clarification",
        "description": "Ask one focused question when missing information could change the classification or assessment. Ask only once for each missing detail. Use ambiguity_between to identify the competing claim types. If the response is NO_RESPONSE, do not ask again.",
        "input_schema": {
            "type": "object",
            "properties": {
                "question": {"type": "string"},
                "ambiguity_between": {
                    "type": "array",
                    "items": {"type": "string", "enum": CLAIM_TYPES},
                    "minItems": 2,
                },
            },
            "required": ["question", "ambiguity_between"],
        },
    },
    {
        "name": "route_to_adjuster",
        "description": "Terminal action for a sufficiently confident claim. Use only after classify_claim and assess_severity. Route to the queue matching the selected claim type. Do not call another terminal tool afterward.",
        "input_schema": {
            "type": "object",
            "properties": {
                "queue": {"type": "string", "enum": CLAIM_TYPES},
                "claim_summary": {"type": "string"},
            },
            "required": ["queue", "claim_summary"],
        },
    },
    {
        "name": "escalate_to_human",
        "description": "Terminal action when the claim is ambiguous, confidence is insufficient, or human review is needed. Provide a reason and a complete structured summary. Do not call another terminal tool afterward.",
        "input_schema": {
            "type": "object",
            "properties": {
                "reason": {"type": "string"},
                "structured_summary": {
                    "type": "object",
                    "properties": {
                        "policy_id": {"type": "string"},
                        "root_cause": {"type": "string"},
                        "candidate_claim_types": {
                            "type": "array",
                            "items": {"type": "string", "enum": CLAIM_TYPES},
                        },
                        "case_facts": {"type": "object"},
                        "recommended_action": {"type": "string"},
                        "confidence": {"type": "number"},
                    },
                    "required": [
                        "policy_id",
                        "root_cause",
                        "candidate_claim_types",
                        "case_facts",
                        "recommended_action",
                        "confidence",
                    ],
                },
            },
            "required": ["reason", "structured_summary"],
        },
    },
]


def _err(category: str, retryable: bool, message: str) -> str:
    return json.dumps({
        "is_error": True,
        "error_category": category,
        "is_retryable": retryable,
        "message": message,
    })


def _ok(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False)


def _t_lookup_policy(session: ClaimSession, inp: dict[str, Any]) -> str:
    policy_id = inp.get("policy_id")

    if not isinstance(policy_id, str):
        return _err("permanent", False, "policy_id must be a string")

    policy = session.policies.get(policy_id)
    if policy is None:
        return _err("permanent", False, f"Policy {policy_id!r} not found")

    return _ok(policy)


def _t_record_claim_fact(session: ClaimSession, inp: dict[str, Any]) -> str:
    field = inp.get("field")
    value = inp.get("value")

    if not isinstance(field, str) or not field.strip():
        return _err("permanent", False, "field must be a non-empty string")

    if not isinstance(value, str):
        return _err("permanent", False, "value must be a string")

    session.case_facts[field] = value

    return _ok({
        "recorded": True,
        "field": field,
        "case_facts_count": len(session.case_facts),
    })


def _t_classify_claim(session: ClaimSession, inp: dict[str, Any]) -> str:
    claim_type = inp.get("claim_type")
    confidence = inp.get("confidence")
    rationale = inp.get("rationale")

    if claim_type not in CLAIM_TYPES:
        return _err("permanent", False, f"claim_type must be one of {CLAIM_TYPES}")

    if (
        not isinstance(confidence, (int, float))
        or isinstance(confidence, bool)
        or not 0 <= confidence <= 1
    ):
        return _err("permanent", False, "confidence must be a number between 0 and 1")

    if not isinstance(rationale, str):
        return _err("permanent", False, "rationale must be a string")

    session.classification = {
        "claim_type": claim_type,
        "confidence": confidence,
        "rationale": rationale,
    }

    return _ok({
        **session.classification,
        "recorded": True,
    })


def _t_assess_severity(session: ClaimSession, inp: dict[str, Any]) -> str:
    severity = inp.get("severity")
    rationale = inp.get("rationale")

    if severity not in SEVERITIES:
        return _err("permanent", False, f"severity must be one of {SEVERITIES}")

    if not isinstance(rationale, str):
        return _err("permanent", False, "rationale must be a string")

    session.severity = {
        "severity": severity,
        "rationale": rationale,
    }

    return _ok({
        **session.severity,
        "recorded": True,
    })


def _t_request_clarification(session: ClaimSession, inp: dict[str, Any]) -> str:
    question = inp.get("question")
    ambiguity_between = inp.get("ambiguity_between")

    if not isinstance(question, str) or not question.strip():
        return _err("permanent", False, "question must be a non-empty string")

    if (
        not isinstance(ambiguity_between, list)
        or len(ambiguity_between) < 2
    ):
        return _err(
            "permanent",
            False,
            "ambiguity_between must be a list containing at least two entries",
        )

    session.clarifications_asked.append({
        "question": question,
        "ambiguity_between": ambiguity_between,
    })

    question_lower = question.casefold()

    for key, reply in session.clarification_responses.items():
        if isinstance(key, str) and key.casefold() in question_lower:
            return _ok({"claimant_reply": reply})

    return _ok({"claimant_reply": "NO_RESPONSE"})


def _t_route_to_adjuster(session: ClaimSession, inp: dict[str, Any]) -> str:
    if session.terminal_called:
        return _err("permanent", False, "A terminal action was already called")

    queue = inp.get("queue")
    claim_summary = inp.get("claim_summary")

    if queue not in CLAIM_TYPES:
        return _err("permanent", False, f"queue must be one of {CLAIM_TYPES}")

    if not isinstance(claim_summary, str):
        return _err("permanent", False, "claim_summary must be a string")

    if session.classification is None:
        return _err("permanent", False, "classify_claim must be called before routing")

    if session.severity is None:
        return _err("permanent", False, "assess_severity must be called before routing")

    if queue != session.classification["claim_type"]:
        return _err(
            "permanent",
            False,
            "queue must match the claim_type recorded by classify_claim",
        )

    record = {
        "claim_id": session.claim_id,
        "policy_id": session.policy_id,
        "claim_type": session.classification["claim_type"],
        "severity": session.severity["severity"],
        "confidence": session.classification["confidence"],
        "rationale": session.classification["rationale"],
        "claim_summary": claim_summary,
        "case_facts": dict(session.case_facts),
    }

    session.routing = record
    _append_jsonl(session.run_dir / "queues" / f"{queue}.jsonl", record)

    return _ok({
        "routed": True,
        "queue": queue,
    })


def _t_escalate_to_human(session: ClaimSession, inp: dict[str, Any]) -> str:
    if session.terminal_called:
        return _err("permanent", False, "A terminal action was already called")

    reason = inp.get("reason")
    structured_summary = inp.get("structured_summary")

    if not isinstance(reason, str):
        return _err("permanent", False, "reason must be a string")

    if not isinstance(structured_summary, dict):
        return _err("permanent", False, "structured_summary must be an object")

    required_fields = [
        "policy_id",
        "root_cause",
        "candidate_claim_types",
        "case_facts",
        "recommended_action",
        "confidence",
    ]

    missing = [key for key in required_fields if key not in structured_summary]

    if missing:
        return _err(
            "permanent",
            False,
            f"structured_summary is missing required fields: {', '.join(missing)}",
        )

    if not isinstance(structured_summary["candidate_claim_types"], list):
        return _err("permanent", False, "candidate_claim_types must be a list")

    if not isinstance(structured_summary["case_facts"], dict):
        return _err("permanent", False, "case_facts must be an object")

    confidence = structured_summary["confidence"]
    if (
        not isinstance(confidence, (int, float))
        or isinstance(confidence, bool)
        or not 0 <= confidence <= 1
    ):
        return _err("permanent", False, "confidence must be a number between 0 and 1")

    record = {
        "claim_id": session.claim_id,
        "policy_id": session.policy_id,
        "reason": reason,
        **structured_summary,
        "case_facts_at_escalation": dict(session.case_facts),
    }

    session.escalation = record
    _append_jsonl(session.run_dir / "escalations.jsonl", record)

    return _ok({"escalated": True})


_DISPATCH = {
    "lookup_policy": _t_lookup_policy,
    "record_claim_fact": _t_record_claim_fact,
    "classify_claim": _t_classify_claim,
    "assess_severity": _t_assess_severity,
    "request_clarification": _t_request_clarification,
    "route_to_adjuster": _t_route_to_adjuster,
    "escalate_to_human": _t_escalate_to_human,
}


def make_executor(session: ClaimSession):
    """Return a tool executor callable bound to this claim session."""

    def execute(name: str, tool_input: dict[str, Any]) -> str:
        handler = _DISPATCH.get(name)

        if handler is None:
            return _err("permanent", False, f"unknown tool: {name}")

        try:
            return handler(session, tool_input)
        except Exception as exc:
            return _err("transient", True, f"{type(exc).__name__}: {exc}")

    return execute


def _append_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")