from __future__ import annotations

import json
import logging
import math
import re
from collections import Counter
from datetime import timedelta
from functools import lru_cache
from typing import Any

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import IssueGroup, Ticket, ensure_utc, utcnow

logger = logging.getLogger(__name__)

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "in", "on", "at", "to", "for", "of", "with", "by", "from", "up", "about",
    "into", "over", "after", "my", "our", "your", "their", "this", "that",
    "these", "those", "it", "its", "i", "we", "you", "they", "am", "has",
    "have", "had", "do", "does", "did", "but", "and", "or", "not", "no",
    "very", "too", "so", "just", "since", "today", "yesterday", "morning",
    "please", "help", "issue", "problem", "facing", "getting",
}

SYNONYM_MAP = {
    "wifi": "internet",
    "wi-fi": "internet",
    "broadband": "internet",
    "connection": "internet",
    "network": "internet",
    "connectivity": "internet",
    "neighbours": "neighbors",
    "neighbour": "neighbor",
    "neighborhood": "neighbors",
    "neighbourhood": "neighbors",
    "stopped": "down",
    "offline": "down",
    "dead": "down",
    "dropped": "disconnect",
    "dropping": "disconnect",
    "buffering": "slow",
    "lagging": "slow",
    "loading": "slow",
    "invoice": "bill",
    "billing": "bill",
    "charged": "charge",
    "overcharged": "charge",
    "refund": "charge",
    "setup": "install",
    "installation": "install",
}


def _tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9-]+", text.lower())
    tokens: list[str] = []
    for w in words:
        w = w.strip("-")
        if len(w) <= 1 or w in STOPWORDS:
            continue
        mapped = SYNONYM_MAP.get(w, w)
        tokens.append(mapped)
    return tokens


@lru_cache(maxsize=1)
def _load_sentence_transformer():
    """Optionally load Sentence Transformers model if installed in the environment."""
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore

        logger.info("Loading sentence-transformers model all-MiniLM-L6-v2")
        return SentenceTransformer("all-MiniLM-L6-v2")
    except Exception:
        return None


def compute_embedding(text: str) -> tuple[list[float] | None, str]:
    """Compute dense embedding via Sentence Transformers if available.

    Returns (vector_or_none, engine_name). When None, lexical TF-IDF cosine engine is used.
    """
    # Optional Sentence Transformers (local neural embeddings)
    model = _load_sentence_transformer()
    if model is not None:
        try:
            vec = model.encode(text[:2000], normalize_embeddings=True)
            return [float(x) for x in vec.tolist()], "sentence-transformers"
        except Exception as exc:
            logger.warning("SentenceTransformer encoding failed: %s", exc)

    return None, "tfidf-cosine"


def _cosine_vectors(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return max(0.0, min(1.0, dot / (na * nb)))


def _tfidf_cosine(text_a: str, text_b: str, corpus_df: Counter[str], doc_count: int) -> float:
    """Fast, pure-Python TF-IDF cosine similarity enhanced with normalized domain tokens."""
    toks_a = _tokenize(text_a)
    toks_b = _tokenize(text_b)
    if not toks_a or not toks_b:
        return 0.0

    # Add bigrams for stronger phrase similarity (e.g. "entire area", "internet down")
    bigrams_a = [f"{toks_a[i]}_{toks_a[i+1]}" for i in range(len(toks_a) - 1)]
    bigrams_b = [f"{toks_b[i]}_{toks_b[i+1]}" for i in range(len(toks_b) - 1)]

    ca = Counter(toks_a + bigrams_a)
    cb = Counter(toks_b + bigrams_b)

    vocab = set(ca.keys()) | set(cb.keys())
    dot = 0.0
    norm_a = 0.0
    norm_b = 0.0
    n = max(doc_count, 2)

    for term in vocab:
        df = corpus_df.get(term, 1)
        idf = math.log((n + 1) / (df + 1)) + 1.0
        wa = (1.0 + math.log(ca[term])) * idf if ca[term] > 0 else 0.0
        wb = (1.0 + math.log(cb[term])) * idf if cb[term] > 0 else 0.0
        dot += wa * wb
        norm_a += wa * wa
        norm_b += wb * wb

    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (math.sqrt(norm_a) * math.sqrt(norm_b))))


def find_similar_tickets(
    db: Session,
    subject: str,
    description: str,
    area: str | None = None,
    exclude_ticket_id: int | None = None,
    embedding: list[float] | None = None,
    limit: int = 5,
) -> tuple[list[dict[str, Any]], str]:
    """Find similar/duplicate recent tickets using embeddings or TF-IDF cosine similarity."""
    settings = get_settings()
    cutoff = utcnow() - timedelta(hours=max(settings.outage_window_hours * 7, 168))

    query_text = f"{subject} {description}".strip()
    query_area = (area or "").strip().lower()

    recent_tickets = (
        db.query(Ticket)
        .filter(Ticket.created_at >= cutoff)
        .order_by(Ticket.created_at.desc())
        .limit(200)
        .all()
    )

    if exclude_ticket_id is not None:
        recent_tickets = [t for t in recent_tickets if t.id != exclude_ticket_id]

    if not recent_tickets:
        return [], "tfidf-cosine"

    # Build document frequency counter across recent tickets
    corpus_df: Counter[str] = Counter()
    for t in recent_tickets:
        toks = _tokenize(f"{t.subject} {t.description}")
        bigrams = [f"{toks[i]}_{toks[i+1]}" for i in range(len(toks) - 1)]
        for term in set(toks + bigrams):
            corpus_df[term] += 1

    q_toks = _tokenize(query_text)
    q_bigrams = [f"{q_toks[i]}_{q_toks[i+1]}" for i in range(len(q_toks) - 1)]
    for term in set(q_toks + q_bigrams):
        corpus_df[term] += 1

    doc_count = len(recent_tickets) + 1
    engine_used = "tfidf-cosine"
    results: list[dict[str, Any]] = []

    for t in recent_tickets:
        t_text = f"{t.subject} {t.description}".strip()
        score: float
        if embedding and t.embedding_json:
            try:
                other_vec = json.loads(t.embedding_json)
                if isinstance(other_vec, list) and len(other_vec) == len(embedding):
                    score = _cosine_vectors(embedding, other_vec)
                    engine_used = "dense-embedding"
                else:
                    score = _tfidf_cosine(query_text, t_text, corpus_df, doc_count)
            except Exception:
                score = _tfidf_cosine(query_text, t_text, corpus_df, doc_count)
        else:
            score = _tfidf_cosine(query_text, t_text, corpus_df, doc_count)

        # Small contextual boost if reported from the exact same service area
        same_area = bool(query_area and t.area and t.area.strip().lower() == query_area)
        if same_area and score >= 0.25:
            score = min(1.0, score + 0.08)

        if score >= settings.similarity_related_threshold:
            results.append(
                {
                    "ticket_id": t.id,
                    "ticket_code": t.ticket_code,
                    "subject": t.subject,
                    "area": t.area,
                    "category": t.category,
                    "priority": t.priority,
                    "status": t.status,
                    "similarity_score": round(score, 3),
                    "is_duplicate_candidate": score >= settings.similarity_duplicate_threshold,
                    "same_area": same_area,
                    "issue_group_id": t.issue_group_id,
                    "created_at": ensure_utc(t.created_at).isoformat() if t.created_at else None,
                }
            )

    results.sort(key=lambda item: item["similarity_score"], reverse=True)
    return results[:limit], engine_used


def _generate_group_code(db: Session) -> str:
    last = db.query(IssueGroup).order_by(IssueGroup.id.desc()).first()
    next_num = (last.id + 101) if last else 101
    while db.query(IssueGroup).filter(IssueGroup.group_code == f"INC-{next_num}").first():
        next_num += 1
    return f"INC-{next_num}"


def evaluate_and_group_issue(
    db: Session,
    ticket: Ticket,
    similar_tickets: list[dict[str, Any]],
) -> tuple[IssueGroup | None, bool]:
    """Attach a ticket to an existing/new IssueGroup when related complaints or outages appear.

    Returns (issue_group_or_none, newly_detected_outage_bool).
    """
    settings = get_settings()
    if not similar_tickets and not ticket.is_outage_suspected:
        return None, False

    window_start = utcnow() - timedelta(hours=settings.outage_window_hours)
    recent_similar_ids = []
    for sim in similar_tickets:
        other = db.get(Ticket, sim["ticket_id"])
        if other and ensure_utc(other.created_at) >= window_start:
            recent_similar_ids.append((other, sim))

    # Case 1: One of the similar tickets in the SAME area already belongs to an active IssueGroup
    for other, sim in recent_similar_ids:
        if other.issue_group_id:
            group = db.get(IssueGroup, other.issue_group_id)
            if not group or group.status not in ("Investigating", "Confirmed Outage"):
                continue
            same_area_group = bool(
                group.area
                and ticket.area
                and group.area.strip().lower() == ticket.area.strip().lower()
            )
            if not same_area_group and group.suspected_outage:
                continue
            if same_area_group or sim["similarity_score"] >= settings.similarity_duplicate_threshold:
                ticket.issue_group_id = group.id
                if group.suspected_outage or ticket.is_outage_suspected:
                    group.suspected_outage = True
                    ticket.is_outage_suspected = True
                    if group.severity not in ("Critical",):
                        group.severity = "Critical"
                group.updated_at = utcnow()
                db.flush()
                return group, False

    # Case 2: Multiple similar tickets in the same area or high-similarity cluster -> create IssueGroup
    same_area_matches = [
        (other, sim)
        for other, sim in recent_similar_ids
        if other.area.strip().lower() == ticket.area.strip().lower()
    ]
    is_area_outage = (
        len(same_area_matches) + 1 >= settings.outage_min_tickets
        and (
            ticket.category in ("Service Outage", "Technical")
            or ticket.is_outage_suspected
            or any(o.is_outage_suspected for o, _ in same_area_matches)
        )
    )
    should_group = is_area_outage or (
        len(recent_similar_ids) > 0
        and recent_similar_ids[0][1]["similarity_score"] >= settings.similarity_duplicate_threshold
    )

    if not should_group:
        return None, False

    # Collect linked tickets
    group_targets = [o for o, _ in (same_area_matches if same_area_matches else recent_similar_ids[:4])]
    total_affected = len(group_targets) + 1
    outage_flag = is_area_outage or ticket.is_outage_suspected

    title = (
        f"Possible Area Outage — {ticket.area}"
        if outage_flag
        else f"Related {ticket.category} Reports — {ticket.area}"
    )
    severity = "Critical" if (outage_flag and total_affected >= 2) else ticket.priority
    summary = (
        f"Detected {total_affected} similar complaints in {ticket.area} within the last "
        f"{settings.outage_window_hours}h. Latest report: {ticket.subject}."
    )

    group = IssueGroup(
        group_code=_generate_group_code(db),
        title=title,
        category="Service Outage" if outage_flag else ticket.category,
        area=ticket.area,
        severity=severity,
        status="Investigating",
        suspected_outage=outage_flag,
        summary=summary,
    )
    db.add(group)
    db.flush()

    ticket.issue_group_id = group.id
    if outage_flag:
        ticket.is_outage_suspected = True

    for other in group_targets:
        if not other.issue_group_id:
            other.issue_group_id = group.id
        if outage_flag:
            other.is_outage_suspected = True

    db.flush()
    return group, outage_flag
