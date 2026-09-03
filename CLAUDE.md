# Whisper CZ/EN — Project Context

Local audio/video transcription using whisper.cpp on macOS (Apple Silicon, Metal GPU). Two scripts: Czech (`prepsat.sh`) and English (`transcribe.sh`).

## Project Structure

```
whisper-cz-en/
├── transcribe.sh          # English transcription script
├── prepsat.sh             # Czech transcription script
├── README.md              # Public documentation
├── CLAUDE.md              # This file — project context for AI agents
├── LICENSE                # MIT license
├── .gitignore             # Ignores media, venv, outputs, .claude/
└── whisper.cpp/           # Git submodule — whisper.cpp v1.8.3
    ├── build/bin/whisper-cli
    └── models/
        ├── ggml-large-v3.bin          # 3.1 GB — primary transcription model
        └── ggml-silero-v6.2.0.bin     # 865 KB — VAD model
```

## Scripts

Both scripts share identical architecture — only language and output extension differ.

### `transcribe.sh` (English)

- Usage: `./transcribe.sh [--txt|--srt] <file>`
- Language flag: `-l en`
- Output: `.txt` + `.srt` (default both, `--txt` or `--srt` for single)

### `prepsat.sh` (Czech)

- Usage: `./prepsat.sh [--md|--srt] <file>`
- Language flag: `-l cs`
- Output: `.md` + `.srt` (default both, `--md` or `--srt` for single)

## Processing Pipeline

Both scripts follow the same 3-phase pipeline:

1. **Convert** — ffmpeg converts input to WAV (16kHz, mono, PCM s16le)
2. **Split** — Audio is split into 5-minute chunks (configurable via `CHUNK_MINUTES`)
3. **Transcribe** — Each chunk is transcribed independently by whisper-cli

SRT output is post-processed: timestamps are offset by chunk position and sequence numbers are renumbered globally. The transcription loop's stdout is redirected to a temp file, then moved to the final `.srt`. Whisper-cli stdout/stderr must be `>/dev/null 2>&1` to prevent raw output from leaking into the SRT file.

## Anti-Hallucination Strategy

Whisper hallucinates repetitive text during silence or unclear audio. Three countermeasures:

1. **Chunking** — 5-minute segments; model starts fresh each chunk and cannot propagate loops
2. **Silero VAD** — Voice Activity Detection skips silent segments, removing hallucination triggers
3. **Decoder parameters:**
   - `-mc 0` — zero max context (no previous text carried over between segments)
   - `-et 2.0` — lower entropy threshold (faster fallback on confusion)
   - `-ml 80` — max segment length 80 chars
   - `--suppress-nst` — suppress non-speech tokens

## Key Implementation Details

- Whisper-cli is called with `-otxt -osrt` (file output flags) regardless of user's output choice — the unwanted output is simply not collected
- Progress messages use `>&2` to avoid contaminating the stdout-to-SRT redirect
- The `for` loop redirects stdout to a temp file (`/tmp/${BASENAME}_srt_tmp.txt`), which is then moved or deleted based on output flags
- `cat "${CHUNK_OUT}.txt" >> "${BASENAME}.txt"` works inside the redirected loop because `>>` is an explicit redirect that overrides the loop-level redirect
- ffmpeg uses `-y` flag to overwrite without prompting
- All `/tmp/` paths are properly quoted to handle filenames with spaces

## Dependencies

- **whisper.cpp** — compiled with Metal support (`whisper-cli` binary in `whisper.cpp/build/bin/`)
- **ffmpeg / ffprobe** — audio conversion and duration detection
- **bash** — scripts use bash-specific features (`BASH_REMATCH`, `[[ ]]`)

## Updating whisper.cpp

```bash
cd whisper.cpp
git fetch origin
git checkout v1.X.X          # desired tag
cd ..

# Rebuild
cmake -B whisper.cpp/build -S whisper.cpp -DGGML_METAL=ON
cmake --build whisper.cpp/build --config Release -j$(sysctl -n hw.ncpu)

# Commit submodule update
git add whisper.cpp
git commit -m "Update whisper.cpp to vX.X.X"
```

After updating, run `whisper-cli --help` to check for flag changes and update scripts if needed.

## Development Notes

- Model files are large (3.1 GB) — not tracked in git; download via `whisper.cpp/models/download-ggml-model.sh`
- VAD model: download via `whisper.cpp/models/download-vad-model.sh silero-v6.2.0`
- Media files in the project root are user data, not project assets (ignored by `.gitignore`)
- `.md`, `.txt`, and `.srt` files in the root (other than README/CLAUDE) are transcription outputs
- When modifying whisper-cli flags, verify against `whisper-cli --help` — the flag set varies by whisper.cpp version

---

# Repeatable Task: Podcast Publishing Package

Standing request — run this whole pipeline whenever asked to "prepare a podcast
episode / make subtitles + YouTube + Spotify" for a given video.

## Original brief (verbatim intent)

> Use the whisper tool in this project on a given podcast video to produce:
> subtitles, a YouTube description, hook titles, chapters, keywords. Put the
> subtitles in the **same folder as the video**. Put the YouTube info in
> `youtube.txt` in that folder. Also create an attention-grabbing YouTube
> **thumbnail** built from a suitable frame of the video (real footage/graphics),
> into the same folder. The YouTube file must include chapters and **3 hook-title
> variants for A/B testing**. **Fix the subtitles** so no line is left with an
> orphan word, **keeping the timing exactly**, and **translate them to English**
> preserving the meaning. Also create `spotify.txt` adapting the text for a
> Spotify podcast.

## Deliverables (all into the video's folder, `<BASE>` = video filename without extension)

| File | Content |
|---|---|
| `<BASE>.srt` / `<BASE>.md` | raw whisper output (reference; `.md` is the source text for metadata) |
| `<BASE>.cs.srt` | final Czech subtitles — orphan-fixed, balanced ≤2 lines, timing identical to raw |
| `<BASE>.en.srt` | English translation — identical cue numbers + timestamps, meaning preserved |
| `youtube.txt` | 3 A/B hook titles + description + timestamped chapters + keywords/tags + hashtags |
| `spotify.txt` | episode notes adapted for Spotify (descriptive, no "like & subscribe", chapter timestamps) |
| `thumbnail.jpg` | 1280×720, <2 MB — graded video frame + bold Czech hook text + project logo badge |
| `thumbnail_source.jpg` | the raw chosen frame (for later re-editing) |

## Defaults (confirm only if ambiguous)

- Source = the finished **horizontal** episode file (not the vertical/Shorts cut).
- Metadata language (`youtube.txt`, `spotify.txt`, chapters, hooks, keywords) = **Czech**.
- Subtitles = Czech (fixed) **and** English translation.
- Thumbnail text = Czech; auto-pick the strongest frame, then show the user for approval.

## Steps

### 1. Transcribe (Czech)

```bash
cd "<folder containing the video>"          # outputs land in CWD
/ABS/PATH/whisper-cz-en/prepsat.sh "<video file>"   # → <BASE>.md + <BASE>.srt
```

Run it backgrounded — ~44 min of audio ≈ 9 chunks ≈ 15–40 min on Metal.
For an English-language source use `transcribe.sh` instead.

### 2. Fix orphan words / line wrapping → `<BASE>.cs.srt`

Use `scripts/srt_reflow.py` (Python 3, stdlib only):

```bash
python3 scripts/srt_reflow.py "<BASE>.srt" "<BASE>.cs.srt"
```

Guarantees: cue numbers and timestamp lines copied byte-for-byte (timing 1:1),
cue count unchanged, each cue re-wrapped to ≤2 balanced lines, **no line is a
single word** unless the whole cue is one word, `U+FFFD` artifacts stripped.
Also hand-fix obvious mis-hearings of names / domain terms in this pass
(e.g. the "Srnčí záchranka" episode: `Sukně v lese`, `senoseč`, `srnčata`).

### 3. Translate → `<BASE>.en.srt`

Translate cue-by-cue **by the model** (not machine `-tr`), for meaning fidelity.

**Build it verifiably — one output row per cue, checked, from the start.**
Do NOT free-type one big block of N translated lines and zip it against the
timestamps afterwards. That silently drifts: the moment you merge two Czech cues
onto one English line (or split one across two), every later cue is shifted onto
the wrong timestamp, and the whole tail has to be redone. This mistake was made
once here and was expensive to unwind — do not repeat it.

Instead:
1. Dump the cleaned cues to TSV: for each block in `<BASE>.cs.srt`, write
   `<n>\t<start --> end>\t<text>` (one line per cue).
2. Produce the translation as `<n>\t<english>` rows, in small chunks
   (~100 cues), and after every chunk assert `line-number == cue-number`
   (`awk -F'\t' '{if(NR+OFFSET!=$1) print "BAD",NR,$1}'`). Exactly one English
   row per Czech cue — a fragment cue gets a fragment translation, a 2-sentence
   cue gets both sentences.
3. Spot-check content alignment with anchors (proper nouns / numbers that occur
   at known cues: FlightHub, "24 hours", Border Collie, "thirty thousand",
   the domain, guest name, the closing line) — verify each lands on its cue.
4. Assemble, strip the `<n>\t` prefix, pair with the timestamps, then run
   `srt_reflow.py … --no-merge` (cue boundaries already match `<BASE>.cs.srt`
   exactly, so only line-wrapping is needed — never merge here).

Verify: `grep ' --> ' <BASE>.cs.srt` must be byte-identical to
`grep ' --> ' <BASE>.en.srt` and to the raw `<BASE>.srt`; cue counts equal.

### 4. `youtube.txt` (Czech) — from `<BASE>.md` + timestamps from `<BASE>.cs.srt`

Sections, in this order:

- `=== HOOK TITULKY (A/B/C) ===` — 3 distinct titles ≤ ~70 chars, different angles
  (emotion / curiosity gap / concrete number or benefit).
- `=== POPIS ===` — 3–5 paragraphs: what the episode is about, who the guest is,
  key takeaways, a call to action, a spot for links.
- `=== KAPITOLY ===` — first line `00:00`, then ~8–14 topic chapters; each chapter
  time = start of the nearest cue in `<BASE>.cs.srt` at that topic shift. Format
  `MM:SS Label` (or `H:MM:SS`), strictly ascending, ≥3 (valid YouTube chapters).
- `=== KLÍČOVÁ SLOVA / TAGY ===` — ~15–25 comma-separated tags (CZ + a few EN).
- `=== HASHTAGY ===` — 3–5 `#tags`.

### 5. `spotify.txt` (Czech)

Plain text, no thumbnail/CTA talk. Suggested episode title + subtitle, a short
"V tomto díle uslyšíš:" bullet list, guest intro, chapter timestamps (`00:00 …`
lines — Spotify parses them), a spot for links. Derived from the YouTube copy but
more descriptive and less clickbaity.

### 6. Thumbnail → `thumbnail.jpg` (+ `thumbnail_source.jpg`)

Tooling on this machine: **no ImageMagick / no ffmpeg drawtext**. Use **Pillow**
in a venv (`python3 -m venv venv && venv/bin/pip install Pillow`).

1. Sample candidate frames with fast-seek (cheap, don't full-decode the file while
   whisper runs): `for t in …; do ffmpeg -nostdin -ss $t -i "<video>" -frames:v 1 -q:v 2 out_$t.jpg; done`
   Tile them with Pillow to review; pick the strongest frame (large, lit, expressive
   face of the guest; a real in-video graphic/prop is a bonus).
2. Compose 1280×720: crop/scale to the subject on one side, grade
   (contrast ≈1.15, saturation ≈1.25, brightness ≈1.05), dark gradient scrim on the
   text side + top + bottom.
3. Hook text (2–4 words, Czech) in **Impact** (`/System/Library/Fonts/Supplemental/Impact.ttf`,
   full CZ diacritics OK) — white fill, ~7–10 px black stroke, drop shadow; one
   accent line in yellow `#FFE04D`. Keep inside the title-safe area, readable at 320 px wide.
4. Optional: paste the project's real logo/prop cropped from a frame as a small
   rounded badge in a corner.
5. Export JPEG quality ~92 (must be <2 MB). Save the chosen raw frame as `thumbnail_source.jpg`.

`scripts/make_thumbnail.py` is a parametrised template — edit the CONFIG block at
the top (source frame, logo frame + crop, crop box, hook lines, accent colour)
and run it with the venv Python.

### 7. Verify

- All deliverables present in the folder (`ls -la`).
- `grep -c ' --> '` equal across `<BASE>.srt`, `.cs.srt`, `.en.srt`.
- Timestamp lines identical across the three (diff of `grep ' --> '` output empty).
- No text line in `.cs.srt` / `.en.srt` > ~42 chars or a lone word (the script asserts;
  spot-check by eye).
- `youtube.txt`: first chapter `00:00`, times ascending, ≥3.
- `thumbnail.jpg`: 1280×720, <2 MB, text legible when shrunk.
- Skim `youtube.txt` / `spotify.txt` against the transcript for facts, names, tone.

## Notes

- Output files always land in the **current working directory** — `cd` into the
  video's folder before running `prepsat.sh` / `transcribe.sh`.
- Video basenames often contain spaces — quote everything.
- Reading a multi-GB source from an external volume is I/O-heavy; avoid a parallel
  full-decode (e.g. contact-sheet generation) while transcription runs.
- **Lesson (do not repeat):** the English translation must be built as one
  checked row per cue with running line==cue assertions (see step 3). Free-typing
  a block of translated lines and zipping to timestamps afterwards caused an
  alignment drift that shifted the whole tail onto wrong timestamps and forced a
  costly redo.
- `scripts/srt_reflow.py` and `scripts/make_thumbnail.py` are tracked helpers.
  The `venv/` and any per-episode scratch files are git-ignored working files.
