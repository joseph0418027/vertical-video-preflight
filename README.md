# Vertical Video Preflight

Review a vertical cut before delivery. Check an edit plan with Python alone or compare it with a local export using FFmpeg. The tool never posts, uploads or rewrites footage.

## Try it in a clone

Python 3.10 or newer is required. No pip packages are needed to run the source.

```sh
python preflight.py example.json
python preflight.py example.json --subtitles examples/demo.vtt
python -m unittest -v
```

Both samples return `{"issues": []}`. In a copy of example.json change the second cue's start to 1. It now overlaps the first cue, which ends at 2. The checker returns status 1.

## Install and check a video

Optionally run `python -m pip install .` inside a virtual environment for the `vertical-check` command. Install FFmpeg including ffprobe on PATH for media checks. Use trusted local files.

```sh
vertical-check example.json --video cut.mp4 --audio --subtitles examples/demo.srt --compare previous.mp4
```

| Option | Behavior |
| --- | --- |
| --video | Compare encoded pixels and container duration against the plan with a 0.25 second tolerance |
| --audio | Inspect the first audio track. Flag missing audio, peak below −50 dB, near-full-scale peaks or silence lasting at least two seconds |
| --subtitles | Replace plan cues for this run with basic UTF-8 SRT or WebVTT |
| --compare | Repeat to detect byte-identical files by SHA-256. Re-encodes can differ |

Exit codes are 0 for clear, 1 for review findings and 2 for input or tool errors. Inspection has a five-minute timeout. Audio levels are diagnostic, not a loudness certification. Caption checks cover timing and text presence, not transcription accuracy. Display rotation, advanced subtitle styling and visual similarity require manual review.

## Plan and library API

Use integer width and height at 9:16, at least 720 × 1280. Set positive seconds and track to campaign or original. The original preset expects 65–90 seconds by editorial choice. Provide captions ordered by start and end in seconds with nonempty text. Set rights_checked and editor_reviewed to true only after human review.

```python
import json
from pathlib import Path
from preflight import check
from vertical_media import subtitles

plan = json.loads(Path("example.json").read_text())
plan["captions"] = subtitles("examples/demo.srt")
print(check(plan))
```

A passing check cannot establish permission, platform eligibility or payout. Included examples are fictional.

## Claude Code

In a trusted clone, use `/plan-cut` for an edit outline, `/review-captions` for timing or `/check-export` for local review. The skills provide instructions. No service credentials are included.

## Participate

Read [Contributing](CONTRIBUTING.md) and [the roadmap](ROADMAP.md). Only use synthetic reproductions in public discussions.
