# Measurement — `youtube:QXpAEzlxGyY`

What was measured, with what, and what the measurement does not prove. The
transcript is **not** in this repository; this file carries the clock and the
hashes that make a citation checkable.

## The work

| field | value |
| --- | --- |
| video id | `QXpAEzlxGyY` |
| title | I Built a Private AI Office in a Briefcase. (Raspberry Pi Cyberdeck) |
| channel | Adriana Rangel - AI for Business |
| handle | `@AIwithAdrianaRangel` |
| channel id | `UCKAnGKnULbuyNQQ9D30bOaw` |
| publish epoch | `1796378410` (2026-12-04T10:00:10Z) |
| runtime | `1072` s (17:52), from `videoDetails.lengthSeconds` |
| end instant | 2026-12-04T10:18:02Z |
| chapters | 12, gapless, 0 → 1072 |
| language | `en` |

## Instruments

| step | instrument |
| --- | --- |
| metadata | `yt-dlp 2025.10.14`, `--skip-download --write-info-json` |
| captions | `yt-dlp`, `--write-auto-subs --sub-langs en-orig,en --sub-format json3` |
| client workaround | `--extractor-args "youtube:player_client=tv_simply,web_embedded,android_vr"` (SABR/web client required this) |
| parser | `lore-video-transcription/scripts/read_captions.py` (stdlib), cue starts |
| acquisition time | 2026-12-05T06:05Z |

## Tracks and confidence

Two named tracks were requested, `en-orig` and `en`. They are **byte-identical**
(`sha256 616627aa…`), so this is **one rendering, not a two-track cross-check**.

| measure | value |
| --- | --- |
| cues carrying text | 420 |
| words | 2,981 (from parser) |
| coverage of scope | 1072.0 s of 1072.0 s (100 %) |
| confidence | **0.80** |

`read_captions.py --confidence` reports a two-track score; two file names over one
byte-identical rendering is one source, so the figure is capped at 0.8.

**Second attempt: recommended.** `why`: single rendering — no cross-check on
wording. `what`: second ASR over the quoted spans, or compare against the
on-screen prompts/code the video displays. `attempted`: none at this pass.

## Caption artifacts

| at | caption rendering | the work | evidence |
| --- | --- | --- | --- |
| `T+04:28` | “Cloud Code” | Claude Code | chapter/title context and the product named in the video |
| `T+02:42` | “M5 stick plus” / `T+07:25` “M5 stick C” | M5StickC Plus (M5Stack) | on-screen device name varies by cue |
| `T+09:44` | “court reporter and a secretary” | figurative (transcription + extraction) | spoken metaphor |

The “Cloud Code” rendering is quoted verbatim where used; the skill names the product as Claude Code.

## Scope

Whole work, `[0, 1072)`. No segment scope was requested.

## Archive decision — the transcript, not the media

- **Transcript artifacts:** held outside every repository in a local off-repo store `kb-lab/video-queue/youtube_QXpAEzlxGyY/` (mode 0700).
- **Media:** **not captured.** No `archive-sources.json` entry names this video,
  and the source is not at risk.
- **Distribution:** local only. Not indexed, not published, not attached to a post.

## Files and hashes

| file | bytes | sha256 |
| --- | --- | --- |
| `QXpAEzlxGyY.info.json` | 540,019 | `e60d1b6c9c1d013c1e35114f10d5b94b5cf4bca70267f433202523ac9716c156` |
| `QXpAEzlxGyY.en-orig.json3` | 323,924 | `616627aa62b580a708dee4ba718cd1a96e3934aec013b0aa368a6f35ac8b2bdb` |
| `QXpAEzlxGyY.transcript.tsv` | 19,018 | `f17a548b9bbee0e5a4ce95e70fbb76e13ca4d1f627778529071cedd43cf7a912` |

`en.json3` was byte-identical to `en-orig.json3` and was not kept twice.
