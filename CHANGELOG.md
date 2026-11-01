# Changelog

## v1.0.0 — 2026-11-01

First tagged release.

### Fixed
- Default mode (`.md`/`.txt` + `.srt`) no longer cuts words in half between subtitle cues. `-ml 80` now runs with `-sow`, so segments split only between words. Reported in #1 by @hunackovo.

### Changed
- whisper.cpp updated from v1.8.3 to v1.9.5 (VAD timestamp fixes, UTF-8 fixes in JSON and segment wrapping, crash fixes on very short audio). Existing installs need to rebuild, see "Updating" in the README. Proposed in #1 by @hunackovo.

### Added
- `tests/run_tests.sh`: end-to-end tests on locally generated speech (macOS `say`).
- "Updating" and "Tests" sections in README.md and README.cs.md.
