# Roadmap

## Available
- JSON plan checks and SRT or WebVTT timing review
- Local FFprobe metadata, FFmpeg audio checks and exact file comparisons
- Python API, command line and Claude Code skills

## Good first contributions
1. **Caption reading speed.** Add an optional characters-per-second warning. Test multiline text and keep the default output unchanged.
2. **Rotation metadata.** Report 90-degree display rotation separately from encoded dimensions. Include a synthetic fixture and document both values.
3. **Audio selection.** Add a zero-based audio track option with an error for missing tracks. Test with two generated tones.

## Longer term
Evaluate perceptual matching with published false-positive tests. Keep processing offline. Discuss a release license before registry distribution.
