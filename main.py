#!/usr/bin/env python3
"""Save the Oversalted Soup entry: a numbered rescue plan, gate-checked.

The plan is stored as structured steps (action, amount, minutes) plus
the one-line explanation the brief asks for. It is validated against
both limits before writing: the sealed gate (1-780 characters) and
the brief itself (at most 120 words, numbered steps, why-line last).
"""

import os
import sys
from pathlib import Path

# Gate from RULES.txt: /output/entry.txt, 1-780 characters.
MAX_CHARS = 780
MIN_CHARS = 1
# Brief limit: at most 120 words, guests in twenty minutes.
MAX_WORDS = 120
TIME_BUDGET_MIN = 20

# Each step: what to do, with the real amount and the minutes it takes.
# Dilution does the real work; the removed broth is frozen, not wasted.
STEPS = [
    ("Ladle out one-third of the broth (about 4 cups) into a jug "
     "and freeze it later as salty stock", 2),
    ("Add 4 cups hot water, 300g frozen peas and 1 small diced "
     "potato; simmer", 10),
    ("Stir in 400g unsalted canned tomatoes, 1 tbsp lemon juice "
     "and 1 tsp sugar; simmer, then taste", 3),
    ("Serve over plain cooked rice or with unsalted bread, "
     "splashing in hot water if still sharp", 2),
]

WHY = ("Why: dilution and unsalted bulk lower the salt in every "
       "spoonful, while acid and sweetness rebalance the flavour.")


def build_plan() -> str:
    """Render the numbered steps, then the why-line, as one text."""
    lines = [f"{i}. {action} ({minutes} min)."
             for i, (action, minutes) in enumerate(STEPS, start=1)]
    lines.append(WHY)
    return "\n".join(lines)


def validate(text: str) -> None:
    """Fail hard if the plan would break the gate or the brief."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(f"gate: {len(text)} chars, need {MIN_CHARS}-{MAX_CHARS}")
    if not text.strip():
        raise ValueError("gate: text is only white space")
    if text != text.strip() or "\t" in text:
        raise ValueError("gate: no leading/trailing space or tabs allowed")
    words = len(text.split())
    if words > MAX_WORDS:
        raise ValueError(f"brief: {words} words, need at most {MAX_WORDS}")
    total_minutes = sum(minutes for _, minutes in STEPS)
    if total_minutes > TIME_BUDGET_MIN:
        raise ValueError(f"brief: {total_minutes} min over the 20-minute budget")
    # Numbered steps in order, and the why-line must come last.
    for i in range(1, len(STEPS) + 1):
        if f"\n{i}. " not in f"\n{text}":
            raise ValueError(f"brief: step {i} is not numbered")
    if not text.rstrip().endswith(WHY):
        raise ValueError("brief: the why-line must end the plan")
    text.encode("utf-8")  # gate requires UTF-8 text


def main() -> int:
    plan = build_plan()
    validate(plan)

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_text(plan, encoding="utf-8")

    # Read back and verify byte-for-byte what the judge will see.
    written = out_path.read_bytes()
    if written != plan.encode("utf-8"):
        raise ValueError("read-back mismatch: entry.txt differs from the plan")
    validate(written.decode("utf-8"))

    print(f"wrote {out_path} ({len(plan)}/{MAX_CHARS} chars, "
          f"{len(plan.split())}/{MAX_WORDS} words)")
    print(plan)
    return 0


if __name__ == "__main__":
    sys.exit(main())
