from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from typing import Any

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

VALID_CATEGORIES = [
    "Service Outage",
    "Technical",
    "Billing",
    "Installation",
    "Account",
    "General",
]
VALID_PRIORITIES = ["Critical", "High", "Medium", "Low"]
VALID_SENTIMENTS = ["Negative", "Neutral", "Positive"]


@dataclass
class AnalysisOutput:
    category: str
    priority: str
    sentiment: str
    summary: str
    is_outage_suspected: bool
    extracted_entities: dict[str, Any] = field(default_factory=dict)
    suggested_response: str = ""
    analysis_source: str = "rule_based_fallback"
    confidence: float = 0.72
    fallback_reason: str | None = None
    raw_json: str | None = None


def _normalize_choice(value: str | None, valid: list[str], default: str) -> str:
    if not value:
        return default
    v = value.strip().lower()
    for item in valid:
        if item.lower() == v:
            return item
    for item in valid:
        if item.lower() in v or v in item.lower():
            return item
    return default


def _build_suggested_response(
    category: str,
    priority: str,
    sentiment: str,
    area: str,
    is_outage: bool,
) -> str:
    empathy = (
        "We sincerely apologize for the inconvenience this has caused. "
        if sentiment == "Negative"
        else "Thank you for reaching out to ClientDesk Support. "
    )
    if is_outage or category == "Service Outage":
        return (
            f"{empathy}Multiple service alerts indicate a possible connectivity disruption in {area}. "
            "Our Network Operations team has escalated this incident to top priority and is actively "
            "investigating the upstream link. We will send you live restoration updates as soon as "
            "engineers confirm an ETA."
        )
    if category == "Technical":
        eta = "within 1 hour" if priority in ("Critical", "High") else "within 4 hours"
        return (
            f"{empathy}We have logged your technical issue and routed it to our Network Engineering team. "
            f"A technician will inspect your line diagnostics and contact you {eta}. In the meantime, "
            "please keep your router powered on so we can run remote checks."
        )
    if category == "Billing":
        return (
            f"{empathy}Your billing inquiry has been assigned to our Billing Specialist team. "
            "We are reviewing your invoice, recent payments, and account ledger, and will share a "
            "detailed breakdown along with any required adjustment shortly."
        )
    if category == "Installation":
        return (
            f"{empathy}We have registered your installation/relocation request for {area}. "
            "Our Field Operations coordinator will reach out shortly to confirm technician availability "
            "and your preferred time slot."
        )
    if category == "Account":
        return (
            f"{empathy}Our Account Services team has received your request and will verify your account "
            "details before applying the requested update securely."
        )
    return (
        f"{empathy}Our support team has received your request and assigned a ticket ID for tracking. "
        "A representative will follow up with you shortly."
    )


def analyze_with_rules(
    subject: str,
    description: str,
    area: str | None = None,
    channel: str | None = None,
    fallback_reason: str | None = None,
) -> AnalysisOutput:
    """Deterministic rule-based complaint classifier used when Groq API is unavailable."""
    combined = f"{subject} {description}".lower()
    effective_area = (area or "").strip() or "Central Zone"

    # Extract area hints if mentioned inside complaint text
    area_match = re.search(
        r"\b(sector\s*\d+|block\s*[a-z0-9]+|phase\s*\d+|zone\s*[a-z0-9]+|"
        r"north\s+park|south\s+city|east\s+avenue|west\s+end|downtown|central\s+zone|"
        r"green\s+valley|lake\s+view|oak\s+ridge|riverside)\b",
        combined,
    )
    detected_area = area_match.group(1).title() if area_match else effective_area

    # Detect outage keywords
    outage_patterns = [
        r"\bentire area\b",
        r"\bwhole area\b",
        r"\bseveral neighbo",
        r"\ball neighbo",
        r"\bmultiple (houses|customers|users|people|offices)\b",
        r"\barea[\s-]*wide\b",
        r"\boutage\b",
        r"\bfiber cut\b",
        r"\bmain line\b",
        r"\bneighborhood\b",
        r"\bsame issue\b",
        r"\bno one in\b",
        r"\beveryone in\b",
    ]
    is_outage = any(re.search(p, combined) for p in outage_patterns)

    # Category classification
    category_scores: dict[str, int] = {c: 0 for c in VALID_CATEGORIES}
    keyword_map = {
        "Service Outage": [
            "entire area", "outage", "neighbors", "neighbours", "fiber cut",
            "area-wide", "whole street", "blackout", "everyone", "main cable",
        ],
        "Technical": [
            "internet", "wifi", "wi-fi", "router", "modem", "slow", "disconnect",
            "dropping", "packet loss", "latency", "ping", "red light", "los light",
            "no connection", "stopped working", "down since", "bandwidth", "speed",
            "broadband", "fiber", "signal", "out of service", "not working",
        ],
        "Billing": [
            "bill", "invoice", "charged", "overcharged", "payment", "refund",
            "double charge", "receipt", "auto-pay", "autopay", "debit", "amount",
            "subscription fee", "late fee", "plan charge", "upi", "card",
        ],
        "Installation": [
            "install", "installation", "new connection", "relocation", "shift",
            "move my connection", "cable laying", "setup", "technician visit",
            "activation", "activate", "upgrade router",
        ],
        "Account": [
            "password", "login", "portal", "change plan", "upgrade plan",
            "downgrade", "cancel", "terminate", "ownership", "kyc", "email update",
            "phone update", "account locked",
        ],
    }

    for cat, keywords in keyword_map.items():
        for kw in keywords:
            if kw in combined:
                category_scores[cat] += 2 if " " in kw else 1

    if is_outage:
        category_scores["Service Outage"] += 5

    best_category = max(category_scores, key=lambda k: category_scores[k])
    if category_scores[best_category] == 0:
        best_category = "General"

    # Priority & urgency scoring
    critical_terms = [
        "entire area", "whole area", "outage", "fiber cut", "emergency",
        "hospital", "clinic", "security system", "pos down", "all customers",
        "several neighbours", "several neighbors", "no one has internet",
        "business completely stopped", "production down", "multiple offices",
    ]
    high_terms = [
        "completely down", "no internet", "stopped working", "since morning",
        "since yesterday", "office meeting", "work from home", "wfh", "exam",
        "urgent", "asap", "immediately", "critical", "cannot work", "red light",
        "los", "double charged", "overcharged", "hours", "dead",
    ]
    medium_terms = [
        "slow", "buffering", "intermittent", "dropping", "lag", "delay",
        "invoice", "refund", "billing", "installation", "reschedule",
        "not resolved", "still waiting", "follow up",
    ]

    if is_outage or any(t in combined for t in critical_terms):
        priority = "Critical"
        confidence = 0.86
    elif any(t in combined for t in high_terms):
        priority = "High"
        confidence = 0.81
    elif any(t in combined for t in medium_terms) or best_category in ("Technical", "Billing"):
        priority = "Medium"
        confidence = 0.76
    else:
        priority = "Low"
        confidence = 0.70

    # Sentiment detection
    negative_terms = [
        "angry", "frustrated", "worst", "terrible", "unacceptable", "pathetic",
        "annoyed", "cannot", "can't", "failed", "down", "stopped", "broken",
        "slow", "overcharged", "wrong", "never", "nobody", "cancel", "fed up",
        "ridiculous", "no response", "losing money", "disappointed", "useless",
    ]
    positive_terms = [
        "thank", "thanks", "appreciate", "great", "helpful", "good service",
        "happy", "excited", "quick", "resolved",
    ]
    neg_hits = sum(1 for t in negative_terms if t in combined)
    pos_hits = sum(1 for t in positive_terms if t in combined)

    if neg_hits > pos_hits:
        sentiment = "Negative"
    elif pos_hits > neg_hits:
        sentiment = "Positive"
    else:
        sentiment = "Neutral"

    # Entity extraction
    devices = [d for d in ["router", "modem", "ont", "fiber cable", "wi-fi", "wifi", "set-top box", "app", "portal"] if d in combined]
    impact_flags = [
        f for f in ["office meetings", "work from home", "wfh", "online class", "exam", "business", "pos", "entire area"]
        if f in combined
    ]
    duration_match = re.search(
        r"\b(since\s+(?:morning|yesterday|last\s+night|\d+\s*(?:am|pm))|for\s+\d+\s*(?:hours?|hrs?|days?|minutes?|mins?))\b",
        combined,
    )
    speed_match = re.search(r"\b(\d+(?:\.\d+)?\s*(?:mbps|kbps|gbps))\b", combined)
    amount_match = re.search(r"(?:rs\.?|inr|\$|usd|₹)\s*\d+(?:,\d+)*(?:\.\d+)?", combined)

    extracted_entities: dict[str, Any] = {
        "area": detected_area,
        "channel": channel or "Web",
        "devices_mentioned": sorted(set(devices)),
        "impact": impact_flags,
        "outage_indicator": is_outage,
    }
    if duration_match:
        extracted_entities["duration"] = duration_match.group(1)
    if speed_match:
        extracted_entities["speed_mentioned"] = speed_match.group(1)
    if amount_match:
        extracted_entities["amount_mentioned"] = amount_match.group(0)

    # Concise summary
    clean_subject = subject.strip() or description.strip()[:80]
    if is_outage:
        summary = f"Possible area-wide {best_category.lower()} incident reported in {detected_area}: {clean_subject}."
    else:
        summary = f"{priority}-priority {best_category.lower()} complaint from {detected_area}: {clean_subject}."

    suggested_response = _build_suggested_response(
        best_category, priority, sentiment, detected_area, is_outage
    )

    return AnalysisOutput(
        category=best_category,
        priority=priority,
        sentiment=sentiment,
        summary=summary,
        is_outage_suspected=is_outage,
        extracted_entities=extracted_entities,
        suggested_response=suggested_response,
        analysis_source="rule_based_fallback",
        confidence=confidence,
        fallback_reason=fallback_reason,
    )


def _extract_json_object(text: str) -> dict[str, Any]:
    """Safely parse JSON returned by an LLM even if wrapped in markdown fences."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def analyze_complaint(
    subject: str,
    description: str,
    area: str | None = None,
    channel: str | None = None,
) -> AnalysisOutput:
    """Analyze a customer complaint using Groq API with automatic rule-based fallback."""
    settings = get_settings()
    if not settings.groq_configured:
        return analyze_with_rules(
            subject,
            description,
            area=area,
            channel=channel,
            fallback_reason="GROQ_API_KEY not configured",
        )

    effective_area = (area or "").strip() or "Central Zone"
    prompt = f"""You are an AI triage analyst for ClientDesk, a customer support and service operations platform (commonly used by local ISPs and service businesses).
Analyze the customer complaint below and return ONLY valid JSON with these exact keys:
- "category": one of {json.dumps(VALID_CATEGORIES)}
- "priority": one of {json.dumps(VALID_PRIORITIES)}
- "sentiment": one of {json.dumps(VALID_SENTIMENTS)}
- "summary": concise 1-sentence summary for a support manager
- "is_outage_suspected": boolean (true if multiple customers/entire area/neighborhood/main line outage is implied)
- "extracted_entities": object with keys "area", "devices_mentioned" (array), "impact" (array), "duration" (string or null), "amount_mentioned" (string or null), "outage_indicator" (boolean)
- "suggested_response": empathetic, professional 2-3 sentence reply draft for the support agent
- "confidence": number between 0.0 and 1.0

Context:
- Channel: {channel or "Web"}
- Reported Area: {effective_area}
- Subject: {subject}
- Complaint Text: {description}
"""

    endpoint = "https://api.groq.com/openai/v1/chat/completions"
    payload = {
        "model": settings.groq_model,
        "messages": [
            {
                "role": "system",
                "content": "You are a precise customer support triage engine. Respond strictly with valid JSON matching the requested schema.",
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.15,
        "response_format": {"type": "json_object"},
    }

    try:
        with httpx.Client(timeout=settings.groq_timeout_seconds) as client:
            response = client.post(
                endpoint,
                headers={
                    "Authorization": f"Bearer {settings.groq_api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        choices = data.get("choices") or []
        if not choices:
            raise ValueError("Groq returned no choices")
        text = str(choices[0].get("message", {}).get("content") or "")
        parsed = _extract_json_object(text)

        category = _normalize_choice(parsed.get("category"), VALID_CATEGORIES, "Technical")
        priority = _normalize_choice(parsed.get("priority"), VALID_PRIORITIES, "Medium")
        sentiment = _normalize_choice(parsed.get("sentiment"), VALID_SENTIMENTS, "Neutral")
        is_outage = bool(parsed.get("is_outage_suspected", False))
        if is_outage and category == "Technical":
            category = "Service Outage"
        if is_outage and priority in ("Low", "Medium"):
            priority = "Critical"

        raw_conf = parsed.get("confidence", 0.88)
        try:
            confidence = max(0.0, min(1.0, float(raw_conf)))
        except (TypeError, ValueError):
            confidence = 0.88

        entities = parsed.get("extracted_entities")
        if not isinstance(entities, dict):
            entities = {"area": effective_area, "outage_indicator": is_outage}
        entities.setdefault("area", effective_area)
        entities.setdefault("channel", channel or "Web")
        entities.setdefault("outage_indicator", is_outage)

        summary = str(parsed.get("summary") or f"{priority} {category} ticket from {effective_area}").strip()
        suggested = str(
            parsed.get("suggested_response")
            or _build_suggested_response(category, priority, sentiment, effective_area, is_outage)
        ).strip()

        return AnalysisOutput(
            category=category,
            priority=priority,
            sentiment=sentiment,
            summary=summary,
            is_outage_suspected=is_outage,
            extracted_entities=entities,
            suggested_response=suggested,
            analysis_source="groq",
            confidence=confidence,
            fallback_reason=None,
            raw_json=json.dumps(parsed),
        )
    except Exception as exc:
        logger.warning("Groq analysis failed, using rule-based fallback: %s", exc)
        reason = f"Groq API unavailable ({exc.__class__.__name__})"
        return analyze_with_rules(
            subject,
            description,
            area=area,
            channel=channel,
            fallback_reason=reason,
        )
