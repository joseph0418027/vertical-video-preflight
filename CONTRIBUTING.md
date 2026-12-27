# Contributing

Pick an item in [the roadmap](ROADMAP.md) or open a feature request. Fork the project and work on a topic branch. Use Python 3.10+ and install FFmpeg and FFprobe for integration tests.

1. Reproduce the case with synthetic data. Add a failing unittest before changing behavior.
2. Run `python -m unittest -v`. Check that the render test ran rather than skipped.
3. Run `python preflight.py example.json --subtitles examples/demo.srt`.
4. Open a pull request with the expected JSON, actual output and test environment.

Avoid uploads and network calls. Do not include personal data, source footage, real campaign terms or local reports. Redact paths in logs. Report security issues privately to the maintainer.
