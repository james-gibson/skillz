# Measurement — `youtube:xwUUvw4NGtg`

What was measured, with what, and what the measurement does not prove. The
transcript is **not** in this repository; this file carries the clock and the
hashes that make a citation checkable.

## The work

| field | value |
| --- | --- |
| video id | `xwUUvw4NGtg` |
| title | Claude Code Built Me an AI Desk Pet (esp32 Project) |
| channel | Adriana Rangel - AI for Business |
| handle | `@AIwithAdrianaRangel` |
| channel id | `UCKAnGKnULbuyNQQ9D30bOaw` |
| publish epoch | `1794481200` (2026-11-12T11:00:00Z) |
| runtime | `1157` s (19:17), from `videoDetails.lengthSeconds` |
| end instant | 2026-11-12T11:19:17Z |
| chapters | 12, gapless, 0 → 1157 |
| language | `en` |

## Instruments

| step | instrument |
| --- | --- |
| metadata | `yt-dlp 2025.10.14`, `--skip-download --write-info-json` |
| captions | `yt-dlp`, `--write-auto-subs --sub-langs en-orig,en --sub-format json3` |
| client workaround | `--extractor-args "youtube:player_client=tv_simply,web_embedded,android_vr"` (SABR/web client required this) |
| parser | `lore-video-transcription/scripts/read_captions.py` (stdlib), cue starts |
| acquisition time | 2026-12-05T05:48Z |

## Tracks and confidence

Two named tracks were requested, `en-orig` and `en`. They are **byte-identical**
(`sha256 915de541…`), so this is **one rendering, not a two-track cross-check**.
A quotation here has nothing to check its wording against.

| measure | value |
| --- | --- |
| cues carrying text | 482 |
| words | 3,624 |
| first cue | `0:00.1` |
| last *spoken* cue | `19:14.7` (track tail to 19:17 — 2.3 s after the last words) |
| coverage of scope | 1156.9 s of 1157.0 s (100 %) |
| cue density | 25.0 / min |
| confidence | **0.80** |

`read_captions.py --confidence` prints `0.90` with “tracks 2”, counting files. Two
file names over one byte-identical rendering is one source, so the figure is
capped at 0.8 (single-source, no cross-check).

**Second attempt: recommended.** `why`: single rendering — no cross-check on
wording. `what`: second ASR over the quoted spans, or compare against the
on-screen prompt/code the video displays. `attempted`: none at this pass.

## Pauses and non-speech

Largest gaps between cues: 4.5 s at `1:16.6`, 4.4 s at `0:41.1`, 4.2 s at
`0:12.6`/`5:32.0`. No chapter-sized silence; gaps are normal pauses/demos.

## Caption artifacts

| at | caption rendering | the work | evidence |
| --- | --- | --- | --- |
| throughout | “Cloud Code” / “CloudCode” / “Cloud” | Claude Code | the video title and on-screen context say “Claude Code” |
| `T+01:16` | “ESP32 chip” | ESP32 board/module | generic speech; chapter says “ESP32 project” |
| `T+08:13` | “Cafe Chiapas” | Café Chiapas (fictional) | accent dropped by ASR |

The “Cloud Code” rendering is systematic (the ASR hears “Claude” as “Cloud”) and
is quoted as rendered where a verbatim span is used; the skill names the product
as Claude Code.

## Scope

Whole work, `[0, 1157)`. No segment scope was requested.

## Archive decision — the transcript, not the media

- **Transcript artifacts:** held outside every repository in a local off-repo store `kb-lab/video-queue/youtube_xwUUvw4NGtg/` (mode 0700).
- **Media:** **not captured.** No `archive-sources.json` entry names this video,
  and the source is not at risk.
- **Distribution:** local only. Not indexed, not published, not attached to a
  post. The repo carries the measurement and short quotations, nothing else.

## Files and hashes

| file | bytes | sha256 |
| --- | --- | --- |
| `xwUUvw4NGtg.info.json` | 534,114 | `e669eca4e118227926e9cdd5e1a684659e2bd34dc0bf10c5700b0af707af4499` |
| `xwUUvw4NGtg.en-orig.json3` | 294,592 | `915de541247b3d8548f45d4f3a1be41ee99eb7a1bc7170dac4db0d2e5bc2018a` |
| `xwUUvw4NGtg.transcript.tsv` | 21,841 | `d8df523ff38e2cb82c3c8715b5c0b25d3f534caed028e4e8e59a1cff371171a8` |

`en.json3` was byte-identical to `en-orig.json3` and was not kept twice.
