#!/bin/bash

# End-to-end tests for prepsat.sh / transcribe.sh.
# Generates speech locally with macOS `say` (voices Zuzana + Samantha),
# runs the real scripts and checks the outputs. Nothing leaves the machine.
# Usage: ./tests/run_tests.sh        (~3 min on Apple Silicon)

set -u

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WHISPER_BIN="$REPO/whisper.cpp/build/bin/whisper-cli"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

PASS=0
FAIL=0
ok()   { echo "  ✓ $1"; PASS=$((PASS + 1)); }
fail() { echo "  ✗ $1"; FAIL=$((FAIL + 1)); }
check() { if eval "$2"; then ok "$1"; else fail "$1"; fi; }

# Cue text right after a timestamp line that starts with a letter (no leading
# space) = whisper cut a word in half at a segment boundary.
midword_splits() { awk 'prev ~ / --> / && $0 ~ /^[[:alpha:]]/ {n++} {prev=$0} END {print n+0}' "$1"; }

# Timestamps are non-decreasing across the whole file (chunk offsets applied).
srt_monotonic() {
    grep ' --> ' "$1" | awk '{
        split($1, a, /[:,]/); s = ((a[1]*60 + a[2])*60 + a[3])*1000 + a[4]
        if (s < last) bad++; last = s
    } END {exit bad > 0}'
}

last_start_s() { grep ' --> ' "$1" | tail -1 | awk '{split($1, a, /[:,]/); print (a[1]*60 + a[2])*60 + a[3]}'; }

echo "▶ whisper-cli flags"
HELP="$("$WHISPER_BIN" --help 2>&1)"
for flag in $(grep -ohE '^ +-{1,2}[a-z][a-z-]*' "$REPO/prepsat.sh" "$REPO/transcribe.sh" | tr -d ' ' | sort -u); do
    case "$flag" in --md|--txt|--srt|--words|--help|-h) continue ;; esac
    check "$flag known to whisper-cli" 'grep -qE -- "(^| |,)$flag( |,|$)" <<< "$HELP"'
done

echo "▶ Czech, default mode (2 chunks)"
CZ_SENT="Dnes si povíme, jak vypadá automatizace přepisů zvukových nahrávek v praxi a proč je důležité kontrolovat výsledky ručně. Ministerstvo zemědělství zveřejnilo nejnovější statistiky o nejvýznamnějších zahraničních obchodních partnerech."
for i in $(seq 1 30); do echo "$CZ_SENT [[slnc 1200]]"; done > "$WORK/cz.txt"
say -v Zuzana -f "$WORK/cz.txt" -o "$WORK/cz test.aiff"
mkdir "$WORK/cz" && cd "$WORK/cz"
"$REPO/prepsat.sh" "$WORK/cz test.aiff" >/dev/null 2>&1
check ".md and .srt created (filename with space)" '[ -s "cz test.md" ] && [ -s "cz test.srt" ]'
check ".md contains expected words" 'grep -qi "ministerstvo" "cz test.md"'
check "no word cut in half between cues" '[ "$(midword_splits "cz test.srt")" -eq 0 ]'
check "SRT timestamps non-decreasing" 'srt_monotonic "cz test.srt"'
check "second chunk offset applied (> 300 s)" '[ "$(last_start_s "cz test.srt")" -gt 300 ]'
check "SRT numbered 1..N" '[ "$(grep -cE "^[0-9]+$" "cz test.srt")" -eq "$(grep -c " --> " "cz test.srt")" ]'
check "no temp files left in /tmp" '! ls /tmp/"cz test"_* >/dev/null 2>&1'

echo "▶ Czech, --words"
"$REPO/prepsat.sh" --words "$WORK/cz test.aiff" >/dev/null 2>&1
check "word JSON valid, non-decreasing, no U+FFFD" 'node -e "
const w = JSON.parse(require(\"fs\").readFileSync(\"cz test.json\", \"utf8\"));
if (!Array.isArray(w) || w.length < 200) process.exit(1);
for (let i = 0; i < w.length; i++) {
  if (w[i].text.includes(\"�\") || w[i].end < w[i].start) process.exit(1);
  if (i && w[i].start < w[i - 1].end) process.exit(1);
}"'
check "word SRT has one word per cue" '! grep -vE "^[0-9]+$| --> |^$" "cz test.srt" | grep -q " [^ ]* [^ ]"'

echo "▶ English, transcribe.sh"
say -v Samantha -o "$WORK/en.aiff" "Welcome to the show. Today we talk about local transcription with whisper and why chunking prevents hallucination loops."
mkdir "$WORK/en" && cd "$WORK/en"
"$REPO/transcribe.sh" --txt "$WORK/en.aiff" >/dev/null 2>&1
check "--txt creates only .txt" '[ -s en.txt ] && [ ! -e en.srt ]'
check ".txt contains expected words" 'grep -qi "transcription" en.txt && grep -qi "hallucination" en.txt'

echo ""
echo "Passed: $PASS  Failed: $FAIL"
[ "$FAIL" -eq 0 ]
