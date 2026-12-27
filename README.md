# Vertical Video Preflight

Catch caption overlaps, out-of-range timestamps and missing editorial checks before exporting a vertical cut. Runs locally with Python 3.10+ and no third-party packages.

## Try it

```sh
python preflight.py example.json
python -m unittest -v
```

Copy the example and set the second caption's start to 1. The first cue ends at 2, so the checker reports the overlap and exits with status 1. A clean plan prints an empty issues list and exits with status 0.

## Plan fields

| Field | Expected value |
| --- | --- |
| track | campaign or original |
| width, height | Integer pixels, 9:16 and at least 720 × 1280 |
| seconds | Positive duration. The original story preset uses 65–90 seconds |
| captions | Ordered list of start, end (in seconds) and text |
| rights_checked, editor_reviewed | Boolean confirmations supplied by the reviewer |

The checker reads declared metadata. It cannot inspect footage, grant rights, determine eligibility or publish media. All examples are synthetic.

See [Contributing](CONTRIBUTING.md) for test ideas and privacy guidance.
