---
name: adriana-private-ai-briefcase
description: >-
  Use when building or judging a private, offline AI "office in a briefcase"
  (Raspberry Pi cyberdeck) that keeps secrets on-device — local model on a Pi,
  battery/power-bank operation, no cloud, a field/office Wi-Fi switch, and small
  real-business tests (voice to-do list, formula math, contract overcharge) — or
  when deciding what such a box is and is not good for. An external-expert route
  distilled from one video essay by Adriana Rangel (AI for Business) and credited
  to her, never restated as the lab's own. Adopts common tools for what the
  video leaves open: mechanism-synthesis (power/thermal/radio envelope),
  ty (Wi-Fi modes, hotspot/office topology, lockout risk), mcp-surface-security
  (local web surface, no-cloud claim), agent-governance (what the local AI may
  read/do), research (re-verify model/speed/parts claims), archivist (licence and
  quotation before publishing). Not for pasting secrets into a cloud AI, and not
  for trusting a small local model blindly.
---

# adriana-private-ai-briefcase

A private AI office you can carry — and lock — because the secret never leaves the case.

> **Source (derived work):** [I Built a Private AI Office in a Briefcase. (Raspberry Pi Cyberdeck)](https://www.youtube.com/watch?v=QXpAEzlxGyY) by [Adriana Rangel - AI for Business](https://www.youtube.com/@AIwithAdrianaRangel) (YouTube, 2026-12-04, `QXpAEzlxGyY`).  
> This skill is an independent, attributed summary and route — not the original, not affiliated, and not endorsed. See [Attribution & Source](#attribution--source--keep-this-block) and `references/attribution.md`.

This is the lab's route through one external source. The source is a single video
essay, so the route is a method plus the places it stops — not a build plan, not
a benchmark, and not a substitute for the common tools it names.

## The method, in her order

1. **Start from the secret, not the gadget.** The case exists because the secret formula, contract, and prices should not go to a computer you do not own
   `[T+00:22]`. The rule she ends with: “If it's your secret recipe, your
   contracts, or your margins, keep it in a box you own.” `[T+17:36]`.

2. **Keep the road to the internet out.** “This case has no road to the internet. No cloud, no tech company.” `[T+00:17]`. The AI runs inside the case on a battery; nothing goes to the cloud `[T+00:41]`.

3. **Four parts, one job each.** The brain is a Raspberry Pi 5 (8 GB) running a
   free local model (Gemma 4) and keeping the files; the mic is an M5StickC Plus
   (ESP32) that sends voice to the Pi; the screen is a “cheap yellow display”
   (ESP32 touch screen) for the task list; power is a regular USB-C power bank
   `[T+02:27–03:10]`.

4. **Prove it runs on the battery you actually carry.** She plugged the bank in,
   started the AI, asked a question, and it worked — “no wall outlet” `[T+03:24]`.
   A promise on a power-bank label is not a power budget.

5. **Solve the one-radio lockout before you go to the field.** The Pi has
   “only one Wi-Fi radio, so it can do one” `[T+03:47]`: it can join office Wi-Fi or make its own
   private Wi-Fi, not both. Switching wrong drops it off the office network and “you cannot reach it to switch it back.” `[T+04:21]`. The fix is a physical
   safe switch (a wire under a hatch) built from a Claude Code prompt: wire in =
   field mode (its own private Wi-Fi, no internet); wire out = office mode; and
   and “if something goes wrong, it falls back to office mode on its own, so I can't lock myself out.” `[T+04:48]`.

6. **Test on real small-business jobs.** A voice note becomes a to-do list
   (Whisper transcribes, Gemma 4 extracts tasks) shown on the display
   `[T+09:33–10:06]`. A secret formula is used with step-by-step math so the
   result can be checked `[T+11:27–11:41]`. A contract + invoice check finds an
   overcharge `[T+14:10–14:35]`. None of these need the cloud.

7. **Name the limits honestly.** Good for privacy, no subscription, runs on a
   power bank. Not great for speed (about seven words a second once warmed up,
   first answer can take longer while the AI wakes up), big jobs (small model,
   short documents not a 300-page report), or trusting it blindly — “That's why I always ask it to show the math so I can double check it.” `[T+17:30]`.

## Route — the common tools

The video shows a working briefcase. It does not prove the offline claim, the
power budget, or the safety of the local web surface. Those are the lab's common
tools.

| The gap in the record sounds like | Route to | The artifact it returns |
| --- | --- | --- |
| Will this Pi + model + display + mic + bank actually run on battery/thermally? | `mechanism-synthesis` | a power/thermal/radio envelope and a measured budget (not a label) |
| Two Wi-Fi modes, one radio, a hotspot, a fallback — can I lock myself out? | `ty` | a topology of modes/binds and the failure/fallback path |
| There is a local web UI and a no-cloud claim. What is exposed? | `mcp-surface-security` | an exposure map and a fail-closed check for the local surface |
| The local model reads contracts/formulas. What may it read or do? | `agent-governance` | a least-authority policy (read-only over the case, no exfil path) |
| ~7 words/second, Gemma 4/Whisper on a Pi 5 8 GB — true here? | `research` | primary sources / your own measured runs on your hardware |
| You want to publish the build, the prompt, or a photo. | `archivist` | rights, quotation line, and credit (parts names are nominative) |

Read the member's `SKILL.md` before using it. This router does not restate a
member's method.

## The numbers in the record

| Claim | Offset | What it measures | What it does not |
| --- | --- | --- | --- |
| 4 parts (Pi 5 8 GB, M5StickC Plus, cheap yellow display, USB-C power bank) | `T+02:27` | her bill of materials | prices/variants move; no full BOM cost |
| ran on the power bank, no wall outlet | `T+03:34` | one observed run | duration, load, bank capacity, thermals |
| 15–20 seconds to process and show the list | `T+09:56` | one demo run | model size, prompt, warm/cold state |
| ~7 words/second once warmed up; first answer can take longer | `T+17:12` | her stated behaviour | not a benchmark; hardware/model dependent |
| good for short documents, not a 300-page report | `T+17:24` | a scope limit | exact context/size envelope unmeasured |

A number in a video is a measurement of one run. It is not a benchmark until
reproduced on your own hardware and model.

## What the record cannot establish

- One demo, one machine, no repository, no wiring diagram, no exact model build.
- The car wash / formula / contract are a made-up scenario; the overcharge is a
  demo, not a field audit.
- The "no road to the internet" claim depends on the actual Wi-Fi mode, services,
  and fallback — not asserted here as proven.
- “Cloud Code” is the caption track's rendering of *Claude Code*; kept as an
  artifact, not corrected silently.
- Speed/quality numbers are self-reported for one setup.

## Failure modes this route prevents

1. **Secret goes to the cloud by habit.** The case exists to keep recipe/contract/margins local; treat "no cloud" as a property to verify, not a slogan.
2. **Locked out by the one radio.** A wrong mode switch bricks remote access; the physical switch + fallback is the control.
3. **Battery optimism.** "Runs on a power bank" needs a measured power/thermal budget.
4. **Blind trust in a small model.** Show the math; check short-document outputs.
5. **Attribution drift.** Building from her method and publishing with no credit, or implying endorsement.

## Attribution & Source — keep this block

- **Channel owner:** Adriana Rangel — *Adriana Rangel - AI for Business*
  (`@AIwithAdrianaRangel`), <https://www.youtube.com/@AIwithAdrianaRangel>
- **Source:** "I Built a Private AI Office in a Briefcase. (Raspberry Pi Cyberdeck)",
  <https://www.youtube.com/watch?v=QXpAEzlxGyY>, video id `QXpAEzlxGyY`,
  published 2026-12-04, 17:52, 12 chapters.
- **Licence:** YouTube Standard Licence — all rights reserved. This file is a
  summary with short quotations at cited offsets, for review and criticism. It
  contains no transcript, captions, audio, video, still or code from the video,
  and it grants no rights to any of them. See `references/attribution.md`.
- **Not affiliated.** `adriana-private-ai-briefcase` is the name of this route. It
  is not Adriana Rangel, it does not speak for her, and her publication is not an
  endorsement of this record or of anything built from it.
- **Trademarks** named by the source belong to their owners: Raspberry Pi, Gemma
  and Google, Whisper, ESP32, M5StickC (M5Stack), Claude Code (Anthropic).

Offsets are `T+mm:ss` on the video's own clock and name the caption cue that starts
the quoted span. The transcript lives outside the repo (`references/measurement.md`).

## Do not

- Paste secrets into a cloud AI because "it's faster" — that is the failure this route exists to avoid.
- Claim the build is offline/air-gapped without verifying modes, services, and fallback.
- Trust a small local model's math or extraction without checking (show the math).
- Quote beyond a short span, or include transcript/captions/media/stills/code.
- Present speed/size numbers as guarantees.

## Where the record continues

- `references/measurement.md` — the clock, the tracks, confidence, the second attempt, and the off-repo transcript with its hashes.
- `references/attribution.md` — the licence reading, the quote ledger, reuse rules, and what a reviewer should check.
