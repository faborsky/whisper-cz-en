#!/usr/bin/env python3
"""Repair whisper SRT subtitle text without moving the timeline.

Part of the "Podcast Publishing Package" workflow (see CLAUDE.md).

Passes:
  1. UN-SPLIT WORDS - whisper's `-ml 80` cuts a segment at 80 chars mid-word, so a
     cue ends "...schovan" and the next starts "y a pak..." (no leading space -
     whisper always prefixes a real segment with a space, a hard cut does not).
     The dangling fragment is moved back onto the previous cue's last word. Both
     cues and both timestamps are kept.
  2. MERGE FRAGMENTS - punctuation-only cues (".") and very short lowercase
     continuations are merged into the previous cue when time-contiguous and the
     result stays <= MERGE_MAX_LEN. The merged cue spans prev.start -> cur.end.
  3. REFLOW - each cue is re-wrapped to <=2 balanced lines; no line is a single
     word unless the whole cue is one word. U+FFFD artifacts are stripped.

Every word still appears at essentially the same time - timestamps are never
edited, only cue boundaries within a contiguous run change. Cues are renumbered.

Usage: srt_reflow.py IN.srt OUT.srt [--max 42] [--no-merge]
"""
import re
import sys

MAX_LINE = 42
MERGE_GAP_MS = 500
MERGE_MAX_LEN = 84
SENT_END = tuple('.!?…')


def to_ms(ts):
    h, m, rest = ts.split(':')
    s, ms = rest.split(',')
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def parse(path):
    with open(path, 'r', encoding='utf-8', errors='replace') as fh:
        raw = fh.read().replace('﻿', '')
    cues = []
    for block in re.split(r'\r?\n\r?\n+', raw.strip()):
        lines = [ln.rstrip('\r') for ln in block.split('\n')]
        if len(lines) < 2 or '-->' not in lines[1]:
            continue
        start, end = [p.strip() for p in lines[1].split('-->')]
        rawtext = ' '.join(lines[2:])
        lead_space = rawtext[:1] == ' '
        text = re.sub(r'\s+', ' ', rawtext.replace('�', '')).strip()
        cues.append({'start': start, 'end': end, 'text': text, 'lead': lead_space})
    return cues


def unsplit_words(cues):
    for i in range(1, len(cues)):
        prev, cur = cues[i - 1], cues[i]
        if cur['lead'] or not cur['text'] or not prev['text']:
            continue
        if not (prev['text'][-1:].isalpha() and cur['text'][:1].isalpha()
                and cur['text'][:1].islower()):
            continue
        parts = cur['text'].split(' ', 1)
        frag = parts[0]
        rest = parts[1] if len(parts) > 1 else ''
        prev['text'] = prev['text'] + frag
        cur['text'] = rest
        cur['lead'] = True
    return [c for c in cues if c['text'] or c is cues[-1]]


def merge_fragments(cues):
    if not cues:
        return cues
    out = [dict(cues[0])]
    for cur in cues[1:]:
        prev = out[-1]
        gap = to_ms(cur['start']) - to_ms(prev['end'])
        s = cur['text'].strip()
        punct_only = bool(s) and re.fullmatch(r'[\.,;:!?…"\')\-]+', s) is not None
        tiny = 0 < len(s) <= 2
        cont = s[:1].islower() or s[:1].isdigit()
        joinable = (
            gap <= MERGE_GAP_MS
            and not prev['text'].endswith(SENT_END)
            and (punct_only or tiny or cont)
            and (punct_only or tiny or len(prev['text']) + 1 + len(s) <= MERGE_MAX_LEN)
        )
        if joinable and prev['text']:
            joiner = '' if punct_only else ' '
            prev['text'] = prev['text'].rstrip() + joiner + s
            prev['end'] = cur['end']
        else:
            out.append(dict(cur))
    return out


def wrap(text, max_line=MAX_LINE):
    if len(text) <= max_line:
        return [text]
    words = text.split(' ')
    n = len(words)
    if n == 1:
        return [text]
    best, best_score = None, None
    for i in range(1, n):
        l1, l2 = ' '.join(words[:i]), ' '.join(words[i:])
        over = max(0, len(l1) - max_line) + max(0, len(l2) - max_line)
        score = abs(len(l1) - len(l2)) + over * 120
        if n > 2 and (i == 1 or i == n - 1):
            score += 450
        if words[i - 1][-1:] in '.!?…:;,' and over == 0:
            score -= 10
        if best_score is None or score < best_score:
            best, best_score = (l1, l2), score
    return [best[0], best[1]]


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    inp, outp = sys.argv[1], sys.argv[2]
    max_line = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else MAX_LINE
    do_merge = '--no-merge' not in sys.argv

    cues = parse(inp)
    n_in = len(cues)
    if do_merge:                       # whisper-fragmentation repair (raw SRT only)
        cues = unsplit_words(cues)
        cues = merge_fragments(cues)

    blocks, orphan, longln = [], 0, 0
    for i, c in enumerate(cues, 1):
        lines = wrap(c['text'], max_line) if c['text'] else ['']
        if len(lines) == 2 and len(c['text'].split()) > 2:
            orphan += sum(1 for ln in lines if len(ln.split()) == 1)
        longln += sum(1 for ln in lines if len(ln) > max_line + 6)
        blocks.append(f"{i}\n{c['start']} --> {c['end']}\n" + "\n".join(lines))

    with open(outp, 'w', encoding='utf-8') as fh:
        fh.write("\n\n".join(blocks) + "\n")

    print(f"{inp} -> {outp}")
    print(f"  cues in: {n_in}  out: {len(cues)}  "
          f"unavoidable-orphan-lines: {orphan}  lines>{max_line + 6}: {longln}")


if __name__ == '__main__':
    main()
