# Measurement — `youtube:XCpkjhzfubI`

What was measured, with what, and what the measurement does not prove. The
transcript is **not** in this repository; this file carries the clock and the
hashes that make a citation checkable.

## The work

| field | value |
| --- | --- |
| video id | `XCpkjhzfubI` |
| title | I Built a Private AI Note Taker on a Raspberry Pi (Plaud Alternative) |
| channel | Adriana Rangel - AI for Business |
| handle | `@AIwithAdrianaRangel` |
| channel id | `UCKAnGKnULbuyNQQ9D30bOaw` |
| publish epoch | `1795775424` (2026-11-27T10:30:24Z) |
| runtime | `744` s (12:24), from `videoDetails.lengthSeconds` |
| end instant | 2026-11-27T10:42:48Z |
| chapters | 12, gapless, 0 → 744 |
| language | `en` |
| snapshot at measurement | 47,969 views, 944 likes, 91 comments, 720 subscribers |
| category / tags | Science & Technology; `raspberry pi`, `local AI server`, `self hosted ai`, `m5stickc`, … |

The view and like counts are a snapshot taken during acquisition. They move, and
they are not a quality signal.

## Instruments

| step | instrument |
| --- | --- |
| metadata | `yt-dlp 2025.10.14`, `--skip-download --write-info-json` |
| captions | `yt-dlp`, `--write-auto-subs --sub-langs en-orig,en --sub-format json3` |
| client workaround | `--extractor-args "youtube:player_client=tv,web_embedded,android_vr"`; the default web client returned “The page needs to be reloaded.” |
| parser | `lore-video-transcription/scripts/read_captions.py` (stdlib), cue starts |
| cross-check | `youtube-transcript-api`, track list only |
| acquisition time | 2026-12-05T05:45Z |

## Tracks and confidence

Two named tracks were requested, `en-orig` and `en`. They are **byte-identical**
(`sha256 ca83c20f…`), so this is **one rendering, not a two-track cross-check**.
That is the finding, not a formality: a quotation here has nothing to check its
wording against.

| measure | value |
| --- | --- |
| cues carrying text | 308 |
| words | 2,201 |
| first cue | `0:00.1` |
| last *spoken* cue | `12:21.9` (track tail to 12:24 — 2.1 s after the last words) |
| coverage of scope | 744.0 s of 744.0 s (100 %) |
| cue density | 24.8 / min |
| confidence | **0.80** |

`read_captions.py --confidence` prints `0.90` with “tracks 2”, counting files. Two
file names over one byte-identical rendering is one source, so the figure is
capped at 0.8 by this skill's rubric: single-source, and `limits` says so.

**Second attempt: recommended.** `why`: single rendering — no cross-check on
wording. `what`: run a second ASR over the quoted spans, or compare against the
on-screen prompt text, which the video says is displayed. `attempted`: none at
this pass; that is a recorded finding, not a hidden gap.

## Pauses and non-speech

Largest gaps between cues: 7.1 s at `6:53.6`, 5.4 s at `10:28.6`, 5.0 s at
`8:27.0`. The 7.1 s pause is the button press before the demo call. A gap is not
silence to be filled: no keyframe is placed inside one.

## Caption artifacts

Where the track and the work disagree, both are kept and the record quotes the
rendering it actually read. None of these were silently normalised.

| at | caption rendering | the work | evidence |
| --- | --- | --- | --- |
| `T+01:24`, `T+03:20` | “Plot” | Plaud | the video's own title says “(Plaud Alternative)” |
| `T+02:05` | “M5 Stick C Plus” | M5StickC Plus | chapter 3 title spells it `M5StickC Plus` |
| `T+06:00` (printed `5:60.0`) | “11 Labs” | ElevenLabs | product name; ASR numeral |
| `T+06:17` | “1921681155” | `192.168.1.155` | the sentence continues “is the Pi's address on my Wi-Fi” |
| `T+03:56` | “Gemma 4” | Gemma 4? | spoken name; verify the model and its audio support before repeating |
| chapter 11 | “Open WebUI” | — | appears in the chapter title, never in the narration |
| `T+07:59` | “the cafe” | café | caption track drops the accent |

**Tooling note.** The parser prints one cue as `5:60.0` where the clock reads
`6:00.0`; its formatter does not roll a rounded 59.96 s into the next minute. The
stored TSV keeps the parser's output so the artifact is not edited after the
fact; the offset in a citation is `T+06:00`.

## Scope

Whole work, `[0, 744)`. No segment scope was requested, and every chapter is in
scope. Keyframes in the skill are absolute offsets on the video clock, never
re-zeroed.

## Archive decision — the transcript, not the media

- **Transcript artifacts:** held outside every repository in a local off-repo store `kb-lab/video-queue/youtube_XCpkjhzfubI/` (mode 0700), the
  store the video queue uses for an acquisition. This is a manual acquisition, so
  the provenance file is `.acquisition.json`, not the queue's `.fetch.json`.
- **Media:** **not captured.** No `archive-sources.json` entry names this video,
  and the source is not at risk. Audio/video is a per-clip, risk-based decision;
  “archiving is cheap” is not a reason.
- **Distribution:** local only. Not indexed, not published, not attached to a
  post. The repo carries the measurement and short quotations, nothing else.
- **Upstream copy:** the same artifacts sit in the session temp directory until it
  is reaped; the store copy above is the durable one.

## Files and hashes

| file | bytes | sha256 |
| --- | --- | --- |
| `XCpkjhzfubI.info.json` | 558,532 | `83ce253d350229bb6eeaa296da21ebdf2435219c6164574157e207a4e0f47633` |
| `XCpkjhzfubI.en-orig.json3` | 182,337 | `ca83c20fa8ec07a93106190fcf0c88626528e70d4125ac1116afee073d165e2f` |
| `XCpkjhzfubI.transcript.tsv` | 13,711 | `5341a1177e02ad14c8f12a7c8e2e4428c64dff47d0951ad01c1fd576d4da0589` |

`XCpkjhzfubI.en.json3` is deliberately absent: it was byte-identical to
`en-orig.json3` and keeping two copies would imply a cross-check that did not
happen.

## Reproduce

```sh
python3 -m venv ytenv && ./ytenv/bin/pip install yt-dlp
mkdir vid && cd vid
# 1. the record the clock depends on
../ytenv/bin/yt-dlp --skip-download --write-info-json \
  --extractor-args "youtube:player_client=tv,web_embedded,android_vr" \
  "https://youtu.be/XCpkjhzfubI"
# 2. the tracks, separately, so a 429 on one costs only that track
../ytenv/bin/yt-dlp --skip-download --write-auto-subs \
  --sub-langs "en-orig,en" --sub-format json3 \
  --extractor-args "youtube:player_client=tv,web_embedded,android_vr" \
  "https://youtu.be/XCpkjhzfubI"
# 3. the clock and the confidence
python3 read_captions.py . --info --words --confidence --gaps
```
