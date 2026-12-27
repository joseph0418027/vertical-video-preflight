"""Local files only. No upload or media modification."""
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path


def digest(path):
    hashed = hashlib.sha256()
    with Path(path).open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            hashed.update(block)
    return hashed.hexdigest()


def timestamp(value):
    match = re.fullmatch(r"(?:(\d{2,}):)?([0-5]\d):([0-5]\d)[.,](\d{3})", value)
    if not match:
        raise ValueError("Invalid subtitle timestamp")
    h, m, s, ms = map(int, match.groups("0"))
    return (h * 60 + m) * 60 + s + ms / 1000


def subtitles(path):
    text = Path(path).read_text(encoding="utf-8-sig").strip()
    cues = []
    for block in re.split(r"\n[ \t]*\n+", text):
        lines = block.splitlines()
        if not lines:
            continue
        if lines[0].startswith(("WEBVTT", "NOTE ", "STYLE", "REGION")) and "-->" not in block:
            continue
        if "-->" not in lines[0]:
            lines.pop(0)
        if not lines or "-->" not in lines[0]:
            raise ValueError(f"Missing timing at cue {len(cues)+1}")
        start, _, end = lines.pop(0).partition("-->")
        cues.append(dict(start=timestamp(start.strip()),
                         end=timestamp(end.strip().split(" ")[0]),
                         text="\n".join(lines)))
    return cues


def run(args):
    result = subprocess.run(args, capture_output=True, text=True, errors="replace",
                            stdin=subprocess.DEVNULL, timeout=300)
    if result.returncode:
        raise ValueError(f"{args[0]} failed. Check file format and tool installation.")
    return result


def inspect_media(path, plan, audio=False):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Expected a regular video file")
    args = ["-protocol_whitelist", "file", "-format_whitelist",
            "mov,matroska,webm,avi,mpegts", "-i", str(path)]
    result = run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                  "-of", "json", *args])
    info = json.loads(result.stdout)
    streams = info["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if not video:
        raise ValueError("No video stream")
    duration = float(info["format"].get("duration", "nan"))
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Missing media duration")
    report = dict(width=video["width"], height=video["height"], seconds=duration,
                  has_audio=any(s["codec_type"] == "audio" for s in streams))
    errors = []
    for key in ("width", "height"):
        if report[key] != plan.get(key):
            errors.append(f"Encoded {key} differs from plan")
    if abs(duration - plan["seconds"]) > 0.25:
        errors.append("Duration differs by more than 0.25 seconds")
    if audio:
        if not report["has_audio"]:
            errors.append("No audio track")
        else:
            log = run(["ffmpeg", "-hide_banner", "-nostdin", *args, "-map", "0:a:0",
                       "-af", "volumedetect,silencedetect=n=-50dB:d=2",
                       "-f", "null", "-"]).stderr
            for key in ("mean_volume", "max_volume"):
                match = re.search(key + r": (-?[\d.]+) dB", log)
                if not match:
                    raise ValueError("Could not measure audio")
                report[key + "_db"] = float(match[1])
            report["silence_events"] = log.count("silence_start:")
            if report["silence_events"] or report["max_volume_db"] < -50:
                errors.append("Review quiet audio or sustained silence")
            if report["max_volume_db"] >= -0.1:
                errors.append("Review near-full-scale peaks")
    return report, errors
