# Attribution and rights — `adriana`

The method in `SKILL.md` is Adriana Rangel's. The lab's contribution is the
summary, the offsets, the route to its own tools, and the limits. Nothing here is
a licence to her work.

## Cite it like this

> Adriana Rangel, “I Built a Private AI Note Taker on a Raspberry Pi (Plaud
> Alternative)”, *Adriana Rangel - AI for Business*, YouTube, 27 Nov 2026,
> <https://www.youtube.com/watch?v=XCpkjhzfubI> (`XCpkjhzfubI`), `T+mm:ss`.

Keep the channel, the title, the date, the URL and the offset. A quotation with
an offset is checkable; a paraphrase with none is a rumour.

## What this record is, and is not

- **Is:** an independent summary of the method one video essay presents, with
  short quotations for review and criticism, each at a measured offset.
- **Is:** a route to this lab's own tools, which the video does not contain.
- **Is not:** a transcript, a copy of the captions, a re-upload, or a derivative
  work of the video. No audio, video, still, thumbnail, on-screen code or caption
  file is included, here or in anything published from this repo.
- **Is not:** an endorsement. The channel owner has not reviewed this record, and
  `adriana` is the name of a route in this lab, not a claim about her.

## Licence reading

| question | answer |
| --- | --- |
| Platform licence | YouTube Standard Licence — **all rights reserved**; not Creative Commons |
| May this repo redistribute the video or its audio? | No. |
| May this repo carry the caption track or a transcript? | No. The transcript sits in the off-repo store (`measurement.md`). |
| May this repo quote short passages? | Yes — brief quotation, attributed and offset, for criticism and review, is the normal reading of fair quotation. Keep it short. |
| May a build reuse the method? | Yes. Methods and ideas are not the protected expression; the recording, the words and the images are. Credit the source. |
| May a build reuse on-screen code? | Not from this record — it was never captured, and the video does not license it. Write your own. |
| Trademarks | Plaud, Otter, Pocket, Raspberry Pi, M5Stack, Whisper (OpenAI), Gemma (Google), Claude Code (Anthropic), ElevenLabs, Open WebUI belong to their owners; use is nominative. |

This is a working risk reading, not legal advice. If a use is contested, the
`archivist` skill re-reads the rights before publication.

## Quote ledger

Every spoken quotation in `SKILL.md` is covered here: either it is the row, or the
row's span contains it, and an ellipsis marks an elision inside that span. Word
count is the quoted span, not the sentence around it. Single-word renderings that
are caption artifacts (“Plot”, “11 Labs”, “Gemma 4” as spoken) are listed in
`measurement.md` instead, because the thing to check there is the rendering, not
the wording.

| offset | quotation (verbatim from the caption track) | job |
| --- | --- | --- |
| `T+00:59` | “Maple Street Coffee is a made-up business and my supplier is AI too.” | the demo is fictional, and says so |
| `T+01:24` | “It uploads your recording to its cloud servers to turn it into text.” | the leak the design answers (ASR: “Plot” = Plaud) |
| `T+01:50` | “the biggest concern isn't price, it's privacy” | the stated motive |
| `T+02:01` | “The brain, a Raspberry Pi 5, and the recorder. An M5 Stick C Plus” | the two-part bill of materials |
| `T+02:31` | “Mic, screen, battery, no soldering needed.” | why this board, not the S3 |
| `T+03:10` | “Think of the recorder like a walkie-talkie.” | the dumb-terminal rule |
| `T+03:28` | “When I press stop, the Pi does four things.” | the pipeline |
| `T+04:11` | “took 4 minutes to process just a minute and a half of audio” | the single-model cost |
| `T+04:23` | “Same meeting, just 37 seconds, and it even got the names right.” | the split |
| `T+04:35` | “a court reporter working with a secretary” | the division of labour |
| `T+05:01` | “AI said Sarah would check the invoice” | the wrong-assignee symptom |
| `T+05:19` | “reading a play with all the character names erased” | the root cause, in her image |
| `T+05:38` | “Voice 2 is the one selling coffee. That's Mike.” | the mapping step |
| `T+05:43` | “Six out of six tasks went to the right person.” | the result |
| `T+06:20` | “is the Pi's address on my Wi-Fi. It's not on the internet.” | the exposure claim |
| `T+09:41` | “this was a short call where was like 30 seconds or 45 seconds long” | sample size |
| `T+10:26` | “What did Mike promise and by when?” | the recall question |
| `T+10:57` | “they decided to talk about it another time” | the negative test passed |
| `T+11:47` | “A 30-minute meeting takes my Pi about 20 minutes or so” | the trade, stated |
| `T+12:01` | “Mine only supports English right now.” | the limitation, stated |
| `T+12:03` | “If your meetings involve private client details, money, or staff issues, build it.” | her rule |

Two quotations carry a caption artifact and are quoted as the track rendered
them, not as the product is spelled: `T+01:24` (“Plot”) and `T+06:20`
(“1921681155” on the previous cue). The artifact table is in `measurement.md`.

## Rules for reuse

1. **Cite the channel and the work**, with the URL and the offset. `adriana` is
   not the author of the video and the lab is not the channel.
2. **Do not imply endorsement**, partnership, or review. Do not use her name,
   face, voice or channel art to promote a build.
3. **Do not repost or translate the video**, in whole or in part. That is
   redistribution, and it is outside any quotation reading.
4. **Do not copy the on-screen code.** It was not captured and it is not licensed
   here. Write your own, and test it (`tdd`).
5. **Credit a build derived from the method.** A README line pointing at the video
   is the whole obligation, and it is cheap.
6. **If the channel owner objects to this record**, replace the affected
   quotations with paraphrase, keep the offsets, and record the change in this
   file. Contact is through the channel page; no private address is stored here.

## Reviewer checklist

- [ ] Every quotation in `SKILL.md` appears in the ledger with an offset.
- [ ] No caption file, transcript, media or still is committed under `skills/`.
- [ ] The “not affiliated” line is present, and no wording implies endorsement.
- [ ] The numbers are presented as one run, not as benchmarks.
- [ ] The store copy in `measurement.md` matches its hashes.
