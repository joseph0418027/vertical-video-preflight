"""Offline review of vertical video plans. Python 3.10+."""
import json
import math
import sys
from pathlib import Path


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def check(plan):
    if not isinstance(plan, dict):
        return ["Expected a JSON object"]
    errors = []
    w, h = plan.get("width"), plan.get("height")
    if not (type(w) is type(h) is int and w >= 720 and h > 0 and w * 16 == h * 9):
        errors.append("Expected 9:16 at 720x1280 or higher")
    duration = plan.get("seconds")
    if not number(duration) or duration <= 0:
        return errors + ["Provide a positive duration in seconds"]
    if plan.get("track") not in ("original", "campaign"):
        errors.append("Select original or campaign")
    if plan.get("track") == "original" and not 65 <= duration <= 90:
        errors.append("Outside the original story preset of 65 to 90 seconds")
    for key in ("rights_checked", "editor_reviewed"):
        if plan.get(key) is not True:
            errors.append("Missing confirmation for " + key)
    cues = plan.get("captions")
    if not isinstance(cues, list) or not cues:
        return errors + ["Include a nonempty captions list"]
    last = 0
    for i, cue in enumerate(cues, 1):
        if not isinstance(cue, dict):
            errors.append(f"Cue {i} must be an object")
            continue
        start, end = cue.get("start"), cue.get("end")
        if not (number(start) and number(end) and last <= start < end <= duration):
            errors.append(f"Cue {i} overlaps or has invalid timing")
        else:
            last = end
        if not isinstance(cue.get("text"), str) or not cue["text"].strip():
            errors.append(f"Cue {i} needs text")
    return errors


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python preflight.py plan.json")
    try:
        issues = check(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, OverflowError) as exc:
        sys.exit(str(exc))
    print(json.dumps({"issues": issues}, indent=2))
    sys.exit(int(bool(issues)))
