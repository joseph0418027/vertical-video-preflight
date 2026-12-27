"""Offline review of vertical video plans. Python 3.10+."""
import json
import math
import argparse
import subprocess
import sys

from vertical_media import digest, inspect_media, subtitles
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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--audio", action="store_true")
    parser.add_argument("--subtitles", type=Path)
    parser.add_argument("--compare", action="append", type=Path, default=[])
    args = parser.parse_args(argv)
    if (args.audio or args.compare) and not args.video:
        parser.error("--audio and --compare require --video")
    report = {}
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        if args.subtitles and isinstance(plan, dict):
            plan["captions"] = subtitles(args.subtitles)
        issues = check(plan)
        if args.video and isinstance(plan, dict) and number(plan.get("seconds")):
            report["media"], extra = inspect_media(args.video, plan, args.audio)
            issues.extend(extra)
            if args.compare:
                current = digest(args.video)
                for i, other in enumerate(args.compare, 1):
                    if digest(other) == current:
                        issues.append(f"Exact duplicate of comparison {i}")
    except (OSError, ValueError, OverflowError, KeyError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps({"issues": issues, **report}, indent=2))
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
