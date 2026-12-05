---
name: adriana
description: >-
  Use when building or judging a private, local-first AI meeting note taker on a
  Raspberry Pi — button recorder, LAN capture, local transcription,
  speaker-to-name matching, action items, and recall over past meetings — or when
  comparing that build with a cloud AI recorder such as Plaud, Otter or Pocket.
  An external-expert route distilled from one video essay by Adriana Rangel
  (AI for Business) and credited to her, never restated as the lab's own. Adopts
  the common tools for what the video leaves open: ty (LAN topology and binds),
  mcp-surface-security (the phone page as an exposure), agent-governance (what
  the note agent may decide), mechanism-synthesis (recorder and thermal
  envelope), diagnosing-bugs (the wrong-assignee class), research (re-verify the
  model claims), archivist (licence and quotation before publishing a build).
  Not for buying advice on proprietary recorders, and it claims no endorsement.
---

# adriana

> **Source (derived work):** [I Built a Private AI Note Taker on a Raspberry Pi (Plaud Alternative)](https://www.youtube.com/watch?v=XCpkjhzfubI) by [Adriana Rangel - AI for Business](https://www.youtube.com/@AIwithAdrianaRangel) (YouTube, 2026-11-27, `XCpkjhzfubI`).  
> This skill is an independent, attributed summary and route — not the original, not affiliated, and not endorsed. See [Attribution & Source](#attribution--source--keep-this-block) and `references/attribution.md`.

A business owner's answer to the cloud recorder: keep the AI in the room.

This is the lab's route through one external source. The source is a single video
essay, so the route is a method plus the places it stops — not a corpus, not a
testimonial, and not a substitute for the common tools it names.

## Attribution & Source — keep this block

- **Channel owner:** Adriana Rangel — *Adriana Rangel - AI for Business*
  (`@AIwithAdrianaRangel`), <https://www.youtube.com/@AIwithAdrianaRangel>
- **Source:** “I Built a Private AI Note Taker on a Raspberry Pi (Plaud
  Alternative)”, <https://www.youtube.com/watch?v=XCpkjhzfubI>, video id
  `XCpkjhzfubI`, published 2026-11-27, 12:24, 12 chapters.
- **Licence:** YouTube Standard Licence — all rights reserved. This file is a
  summary with short quotations at cited offsets, for review and criticism. It
  contains no transcript, captions, audio, video, still or code from the video,
  and it grants no rights to any of them. See `references/attribution.md`.
- **Not affiliated.** `adriana` is the name of this route. It is not Adriana
  Rangel, it does not speak for her, and her publication is not an endorsement of
  this record or of anything built from it.
- **Trademarks** named by the source belong to their owners: Plaud, Otter,
  Pocket, Raspberry Pi, M5Stack, Whisper (OpenAI), Gemma (Google), Claude Code
  (Anthropic), ElevenLabs, Open WebUI.

Offsets are `T+mm:ss` on the video's own clock, from the publication instant, and
name the caption cue that starts the quoted span. The transcript lives outside the
repo (`references/measurement.md`), so a citation here is verifiable and the work
is not redistributed.

## The method, in her order

1. **Name the leak before naming the device.** The complaint is not price:
   “the biggest concern isn't price, it's privacy” `[T+01:50]`. A cloud recorder
   transcribes by uploading the meeting — “It uploads your recording to its cloud
   servers to turn it into text” `[T+01:24]` (the caption track renders *Plaud* as
   “Plot”). Client names, prices, plans and staff problems are the material that
   leaves the room, so the design starts from what may not leave.

2. **Two parts, and only two.** “The brain, a Raspberry Pi 5, and the recorder. An
   M5 Stick C Plus” `[T+02:01]`. The recorder already carries mic, screen, battery
   and buttons — “Mic, screen, battery, no soldering needed” `[T+02:31]`. The
   rejected alternative was an ESP32-S3 plus a separate microphone, which meant
   soldering pins. Choose the part that removes a skill you do not have.

3. **Make the recorder dumb.** “Think of the recorder like a walkie-talkie”
   `[T+03:10]`. It listens, streams over the office Wi-Fi, and decides nothing;
   every model runs on the Pi. A recorder that transcribes is a second place to
   leak, and a second thing to keep patched.

4. **Fix the cast before the meeting.** The local page takes the owner and the
   other participants before recording, so the model has names to map voices to
   `[T+06:36]`. Names supplied are names not guessed.

5. **Four jobs, in order, on the Pi.** “When I press stop, the Pi does four
   things” `[T+03:28]`: transcribe every word; separate the voices; match voices
   to names; extract action items as who / what / by when `[T+03:33–03:45]`. Keep
   the order — each job is the next one's input, and the wrong order is how you
   get a confident note with the wrong owner.

6. **Split listening from thinking.** Gemma alone “took 4 minutes to process just
   a minute and a half of audio” `[T+04:11]`; Whisper did the same meeting in 37
   seconds “and it even got the names right” `[T+04:23–04:29]`. The division is “a
   court reporter working with a secretary” `[T+04:35]`: Whisper writes it down,
   the local model decides what matters. A general model that can hear is not
   therefore a transcriber, and a cheaper pipeline can beat a bigger model.

7. **Do not prompt-tune a data defect.** Action items went to the wrong person —
   Sarah was credited with an invoice Mike had taken `[T+05:01]` — and changing
   the prompt did not fix it. The cause was structural: “reading a play with all
   the character names erased” `[T+05:19]`. Adding speaker detection (voice
   fingerprint, then a model pass that maps “Voice 2 is the one selling coffee.
   That's Mike” `[T+05:38]`) took it to 6/6 and then 8/8 correct assignments
   `[T+05:43–05:50]`. When a prompt fix fails twice, stop tuning and look for the
   missing field.

8. **Prove recall with a question and a negative.** “What did Mike promise and by
   when?” returns the 50 lb and the 10 lb with Monday `[T+10:26–10:39]`. Then ask
   what was *not* agreed — the tasting event — and require “they decided to talk
   about it another time” `[T+10:57]`. A memory that answers accurately and
   declines to invent is the test; a plausible answer is not.

9. **State where the build loses.** Speed, polish, language: a 30-minute meeting
   takes “about 20 minutes or so” `[T+11:47–11:52]`; their apps, batteries and
   microphones are better `[T+11:55–11:59]`; “Mine only supports English right
   now” `[T+12:01]`. A trade stated is a trade you can defend.

10. **Make the rule, not the recommendation.** “If your meetings involve private
    client details, money, or staff issues, build it” `[T+12:03]`; otherwise buy
    the plug. The privacy claim is the reason to build, so it is also the test for
    whether building is worth the maintenance.

## Route — the common tools

The video builds and shows the appliance. It does not prove the page is private,
model the network, or test the agent's authority. Those are this lab's common
tools, and each is a member here, not a claim copied from the source.

| The gap in the record sounds like | Route to | The artifact it returns |
| --- | --- | --- |
| The phone page is served from the Pi's LAN address, and the claim is “It's not on the internet” `[T+06:20]`. What is actually exposed, to whom? | `mcp-surface-security` | an exposure map, the bind/gate decision, a fail-closed check |
| The recorder sends audio to the Pi over the office Wi-Fi. What starts what, and what talks to what? | `ty` | an executable topology: recorder → AP → Pi service → phone, ingress/egress, startup DAG |
| The agent assigns work to people. May it? | `agent-governance` | a capability policy, advisory-versus-authoritative, an audit trail |
| Is the M5StickC Plus enough, and will a 30-minute meeting finish before the next one? | `mechanism-synthesis` | a component contract (mic, battery, thermal), a budget arithmetic |
| The action item went to the wrong person. Reproduce it. | `diagnosing-bugs` | one failing fixture, the seam (missing speaker labels), a regression test |
| Gemma transcribing audio, 37 seconds, 6/6, 8/8. Are those true here? | `research` | primary sources and a reproduction with its own numbers |
| You want to publish the build, or reuse her footage or wording. | `archivist` | rights, quotation and trademark line, a reuse decision |
| You are writing the Pi service now. | `tdd`, `codebase-design` | tests before code; one deep module around listen → diarise → assign |

Read the member's `SKILL.md` before using it. This router does not restate a
member's method, and a member is allowed to be narrower than the table above.

## The numbers in the record

| Claim | Offset | What it measures | What it does not |
| --- | --- | --- | --- |
| 4 min to process 1.5 min of audio | `T+04:11` | Gemma doing transcription + reasoning on her Pi | one meeting, one Pi, no OS or quantisation stated |
| 37 s for the same meeting | `T+04:23` | Whisper on the same Pi | same; “Same meeting” is her fixture |
| 6/6, then 8/8, tasks assigned to the right person | `T+05:43–05:50` | speaker detection + name matching | two short meetings, English, two speakers |
| a 30-minute meeting ≈ 20 minutes | `T+11:47` | throughput, as an estimate | “about … or so”; no queue, no concurrency |
| English only | `T+12:01` | capability at publication | may have moved; check before repeating |

A number in a video is a measurement of one run. It is not a benchmark until
someone reproduces it on their own hardware — that is the `research` route.

## What the record cannot establish

- One video, one Pi model, no repository and no code shown. The method transfers;
  the implementation does not.
- The demo call is short — “this was a short call where was like 30 seconds or 45
  seconds long” `[T+09:41]` — so the 6/6 and 8/8 results are small samples.
- The supplier is an ElevenLabs voice agent and the business is fictional
  (`Maple Street Coffee`, `T+00:59`). The demo is honest about this; a reader
  should not treat it as a customer case.
- The chapter list names *Open WebUI*; the narration never says it. Do not infer
  the stack from a chapter title alone.
- Views and likes are a snapshot at measurement, not a quality signal.

## Failure modes this route prevents

1. **One model for two jobs.** A model that can hear is not a transcriber; the
   drain is CPU time on the box, and the meeting queue grows silently.
2. **Prompt-tuning a structure problem.** Two failed prompt edits is the signal to
   look for the missing field, not for a better adjective.
3. **“It's not on the internet” as a security claim.** That is a statement about
   one address on one network, not about the page, the port or the credentials.
4. **Benchmark-as-fact.** Repeating 4 min / 37 s / 6-of-6 as if they were general
   properties of the models.
5. **Attribution drift.** Building from her method and publishing it with no
   credit, or worse, implying she endorses the result.

## Do not

- Quote beyond a short span, and never include the transcript, captions, audio,
  video or stills in this repo or in anything published from it.
- Present the numbers above as independent benchmarks.
- Call the LAN page private without reading its exposure (`mcp-surface-security`).
- Let the note agent assign work as an authority rather than an advisory draft
  (`agent-governance`).
- Reuse her footage, audio or wording in a published build without the
  `archivist` decision.

## Where the record continues

- `references/measurement.md` — the clock, the tracks, confidence, the second
  attempt, and the off-repo transcript with its hashes.
- `references/attribution.md` — the licence reading, the quote ledger, reuse
  rules, and what a reviewer should check.
