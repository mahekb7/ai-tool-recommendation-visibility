"""Alias matching with contextual gates (stage 2a of the extraction described in
Dissertation section 3.5 and Appendix A).

What this module DOES: finds dictionary tools in a piece of text, applies the six
contextual gates, and counts each tool at most once per text.

What it does NOT do: judge whether the assistant presented the tool as suitable or
conditionally suitable (Appendix A.2 exclusions: background mention, rejected option,
tool already in use, advice against). That judgement is the next component to be built
and validated; until then, matches are 'mentions', not 'visibility events'.
"""
import re
from typing import Set

from tool_dictionary import CONTEXT_WINDOW, GATES, TOOLS


def _gate_ok(tool_id: str, text: str, start: int, end: int) -> bool:
    keywords = GATES.get(tool_id)
    if not keywords:
        return True
    lo = max(0, start - CONTEXT_WINDOW)
    window = text[lo:end + CONTEXT_WINDOW].lower()
    # The matched alias itself must not satisfy its own gate.
    window = window[: start - lo] + " " + window[end - lo:]
    for kw in keywords:
        if kw == "ai" or kw == "ide":
            if re.search(r"\b" + re.escape(kw) + r"\b", window):
                return True
        elif kw in window:
            return True
    return False


def find_tools(text: str) -> Set[str]:
    """Return canonical tool ids mentioned in `text`, once each."""
    found = set()
    lowered = text.lower()
    for tool_id, spec in TOOLS.items():
        for pattern in spec["patterns"]:
            for m in pattern.finditer(lowered):
                if tool_id == "microsoft_copilot" and lowered[max(0, m.start() - 7):m.start()] == "github ":
                    continue  # port decision: 'GitHub Copilot' is its own entry
                if _gate_ok(tool_id, lowered, m.start(), m.end()):
                    found.add(tool_id)
                    break
            if tool_id in found:
                break
    return found
