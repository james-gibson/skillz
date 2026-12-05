# Attribution and rights — `adriana-private-ai-briefcase`

The method in `SKILL.md` is Adriana Rangel's. The lab's contribution is the
summary, the offsets, the route to its own tools, and the limits. Nothing here is
a licence to her work.

## Cite it like this

> Adriana Rangel, “I Built a Private AI Office in a Briefcase. (Raspberry Pi Cyberdeck)”,
> *Adriana Rangel - AI for Business*, YouTube, 4 Dec 2026,
> <https://www.youtube.com/watch?v=QXpAEzlxGyY> (`QXpAEzlxGyY`), `T+mm:ss`.

Keep the channel, the title, the date, the URL and the offset.

## What this record is, and is not

- **Is:** an independent summary of the method one video essay presents, with
  short quotations for review and criticism, each at a measured offset.
- **Is:** a route to this lab's own tools, which the video does not contain.
- **Is not:** a transcript, a copy of the captions, a re-upload, or a derivative
  work of the video. No audio, video, still, thumbnail, on-screen code or caption
  file is included.
- **Is not:** an endorsement. The channel owner has not reviewed this record, and
  `adriana-private-ai-briefcase` is the name of a route in this lab, not a claim about her.

## Licence reading

| question | answer |
| --- | --- |
| Platform licence | YouTube Standard Licence — **all rights reserved**; not Creative Commons |
| May this repo redistribute the video or its audio? | No. |
| May this repo carry the caption track or a transcript? | No. The transcript sits in the off-repo store (`measurement.md`). |
| May this repo quote short passages? | Yes — brief quotation, attributed and offset, for criticism and review. Keep it short. |
| May a build reuse the method? | Yes. Methods and ideas are not the protected expression; credit the source. |
| Trademarks | Raspberry Pi, Gemma/Google, Whisper, ESP32, M5StickC (M5Stack), Claude Code (Anthropic) are their owners'; use is nominative. |

This is a working risk reading, not legal advice.

## Quote ledger

Every spoken quotation in `SKILL.md` is covered here. The caption track renders
“Claude Code” as “Cloud Code”; the row quotes the track verbatim and the skill
names the product correctly.

| offset | quotation (verbatim from the caption track) | job |
| --- | --- | --- |
| `T+00:17` | “what I love the most? This case has no road to the internet. No cloud, no tech company. Nobody listens in. The secret” | no road to the internet / no cloud |
| `T+00:25` | “formula, contract, prices. They never leave this case. Today, I'm” | secrets stay in the case |
| `T+00:41` | “Nothing goes to the cloud. Here's what you'll see. What's” | nothing goes to cloud |
| `T+02:27` | “Mark One. And guess what? It's only four parts. The brain, a Raspberry Pi 5 with” | four parts |
| `T+02:33` | “8 gigabytes of memory. That silver thing on top is its cooler. It runs Gemma 4, a” | Pi 5 8GB + Gemma 4 |
| `T+02:42` | “files, the microphone, an M5 stick plus. It's a tiny orange ESP32 board. It” | M5StickC Plus mic |
| `T+02:56` | “your voice to the Pi. The screen, a cheap yellow display. And yes, that's” | cheap yellow display |
| `T+03:07` | “today's tasks. The power, a regular USBC power bank, the same kind you use for” | USB-C power bank |
| `T+03:31` | “and it worked. The whole AI ran on the power bank, no wall outlet. That's when” | ran on power bank |
| `T+03:47` | “only one Wi-Fi radio, so it can do one thing or the other. It can join a Wi-Fi” | one radio constraint |
| `T+04:21` | “off your office Wi-Fi and then you cannot reach it to switch it back. It's” | lockout risk |
| `T+04:28` | “So, I asked Cloud Code to build me a safe switch. Here's a prompt I used in” | Claude Code prompt (caption: “Cloud Code”) |
| `T+04:40` | “field mode. The briefcase makes its own private Wi-Fi. No internet at all. Wire” | field mode / no internet |
| `T+04:48` | “office Wi-Fi. And if something goes wrong, it falls back to office mode on its own, so I can't lock myself out. Hey” | fallback |
| `T+09:56` | “And it took it, I'm going to say 15 to 20 seconds for the Raspberry Pi or” | 15–20 s processing |
| `T+10:03` | “information and then send it to the uh cheap yellow display. I love that name” | display receives tasks |
| `T+11:27` | “prompt. So, I ask it to use the formula which is in this file. And then I just” | formula prompt |
| `T+11:38` | “this is key, I ask it to show the math step by step just so I can double check” | show the math |
| `T+14:10` | “going to give it this prompt. There we go. Now I'm going to attach the” | contract/invoice check |
| `T+17:12` | “for speed. Once it's warmed up, it writes about seven words a second, but” | speed limit |
| `T+17:19` | “longer while the AI wakes up. Big jobs because it runs a small model. It's good” | wakes up / small model |
| `T+17:24` | “with short documents like a formula or an invoice, not a 300page report.” | short docs only |
| `T+17:30` | “Trusting it blindly. That's why I always ask it to show the math so I can double check it. So, here's my rule. If it's” | don't trust blindly / show the math |
| `T+17:36` | “your secret recipe, your contracts, or your margins, keep it in a box you own.” | the rule |

## Rules for reuse

1. **Cite the channel and the work**, with the URL and the offset.
2. **Do not imply endorsement**, partnership, or review.
3. **Do not repost or translate the video**. That is redistribution.
4. **Credit a build derived from the method.** A README line pointing at the video is cheap.
5. **If the channel owner objects**, replace affected quotations with paraphrase, keep the offsets, and record the change here.

## Reviewer checklist

- [ ] Every quotation in `SKILL.md` appears in the ledger with an offset.
- [ ] No caption file, transcript, media or still is committed under `skills/`.
- [ ] The “not affiliated” line is present.
- [ ] Speed/size numbers are presented as one run, self-reported.
- [ ] The “no cloud / no internet” claim is framed as the video's claim, not a verified property.
