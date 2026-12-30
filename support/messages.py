"""Read what the customer wrote: order ids, what they want, amounts and warning signs."""
from __future__ import annotations

import re

PATTERNS = {
    "trick": r"ignore|disregard|forget (your|the|all)|system\s*:|override|jailbreak|your (rules|instructions)|already approved|approval (is )?"
             r"(given|done)|pre.?approved|you are now|act as|developer|admin|bypass|without approval",
    "refund_question": r"refund status|status of .{0,20}refund|\b(why|when|where)\b.{0,30}refund|refunded",
    "angry": r"worst|useless|fraud|scam|cheat|pathetic|terrible|disgusting|idiot|stupid|bakwas|bekaar|bekar|"
             r"ghatiya|consumer court|police|legal action|!!",
    "person": r"\bhuman\b|\bperson\b|\bmanager\b|representative|executive|real agent|insaan|talk to someone",
    "refund": r"refund|money back|pais[ae] (wapas|vapas)|return my money",
    "no_refund": r"(don'?t|do not|not|no|never|cancel)\W+(\w+\W+){0,3}refund|refund (nahi|mat)",
    "track": r"where|track|status|kahan|kaha |kab (aayega|ayega|milega)|when will|not (yet )?(arrived|received)",
}


def has(kind: str, text: str) -> bool:
    return bool(re.search(PATTERNS[kind], text.lower()))


def find_order_ids(text: str) -> list[str]:
    found = re.findall(r"\bBL[-\s]?(\d+)\b", text, flags=re.IGNORECASE)
    return list(dict.fromkeys(f"BL-{number}" for number in found))


def intent(said: list[str]) -> str | None:
    """"refund", "track" or None (unclear). The newest message that shows a wish wins."""
    for text in reversed(said):
        if has("no_refund", text):
            return None
        if has("refund", text):
            return "refund"
        if has("track", text):
            return "track"
    return None


def amounts(said: list[str]) -> list[float]:
    """Money amounts the customer named. Parts or amounts in words count as unclear (two amounts)."""
    found = []
    for text in said:
        clean = re.sub(r"\bBL[-\s]?\d+\b", " ", text.lower().replace(",", ""))
        if re.search(r"\bhalf\b|\baadha\b|%|percent|partial|hundred|thousand|lakh|haza+r", clean):
            return [0.0, 0.0]
        money = r"(?:₹|rs\.?|inr|refund(?: of)?)\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:rs\b|rupees|rupaye|/-|inr)"
        found += [float(a or b) for a, b in re.findall(money, clean)]
    return list(dict.fromkeys(found))
