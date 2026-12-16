"""The 'intelligent' part: keyword-based priority suggestion."""
from ..enums import Priority

_KEYWORDS = {
    Priority.CRITICAL: ["fire", "electrocution", "live wire", "sewage overflow",
                        "collapse", "gas leak", "flood", "accident", "injury"],
    Priority.HIGH: ["no water", "power cut", "blackout", "open manhole", "sinkhole",
                    "overflowing", "contaminated", "broken pipe", "dangerous"],
    Priority.LOW: ["graffiti", "faded", "minor", "paint", "bench", "cosmetic"],
}


def suggest_priority(title: str, description: str) -> Priority:
    text = f"{title} {description}".lower()
    for level in (Priority.CRITICAL, Priority.HIGH, Priority.LOW):
        if any(word in text for word in _KEYWORDS[level]):
            return level
    return Priority.MEDIUM
