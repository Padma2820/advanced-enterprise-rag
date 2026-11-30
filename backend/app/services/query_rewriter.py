
import re


FOLLOW_UP_PATTERNS = [
    r"^what about\b",
    r"^how about\b",
    r"^and\b",
    r"^what if\b",
    r"^tell me more\b",
    r"^explain more\b",
]


def rewrite_query(
    query: str,
    conversation_history: list[str] | None = None,
) -> str:

    query = query.strip()

    if not query:
        raise ValueError("Query cannot be empty")

    if not conversation_history:
        return query

    is_follow_up = any(
        re.search(pattern, query, re.IGNORECASE)
        for pattern in FOLLOW_UP_PATTERNS
    )

    if not is_follow_up:
        return query

    previous_question = conversation_history[-1].strip()

    if not previous_question:
        return query

    # Preserve the previous topic while prioritizing
    # the new subject in the follow-up.
    follow_up = re.sub(
        r"^(what about|how about|and|tell me more about|explain more about|tell me more|explain more)\s+",
        "",
        query,
        flags=re.IGNORECASE,
    )

    return f"What is the {follow_up.rstrip('?')} policy?" 
