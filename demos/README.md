# Walkthrough video / 作品集走读

| File | Description |
|---|---|
| [`engineering-portfolio-walkthrough.mp4`](engineering-portfolio-walkthrough.mp4) | About 75 seconds, 1920×1080, 24 fps, H.264 video + AAC original ambient audio. The main tour. |
| [`demo-poster.png`](demo-poster.png) | Poster / README thumbnail (1280×720). |
| [`preview.gif`](preview.gif) | Silent looping preview built from eight representative stills; for README autoplay. |
| [`captions.en.srt`](captions.en.srt) | English closed captions, aligned to scene transitions. |
| [`captions.zh.srt`](captions.zh.srt) | Chinese captions, concise translations of the same scenes. |

## What this video is

An original **motion-graphic engineering walkthrough**:

- **Visuals:** approved SmartKitchen emulator screenshots, the synthetic/watermarked Hanlin Console screenshot, and original portfolio diagrams/typography.
- **Motion:** crossfades between designed scenes plus a progress bar; no screen-recording capture, no hidden live app, no real model inference.
- **Audio:** a gentle ambient bed synthesised for this video (original, no third-party music/voice/stock footage). There is no spoken narration; on-screen English captions carry the story.
- **Text:** on-screen captions are English; Chinese captions are provided as a separate SRT. The video is an English-language tour with Chinese product UI visible in screenshots.

## Scene list

| # | Scene | Duration | What it says |
|---:|---|---:|---|
| 1 | Hero | 6.5 s | AI systems, built to be verified |
| 2 | Profile | 6.5 s | Builds the whole path: AI engineering, product systems, operating discipline |
| 3 | SmartKitchen intro | 9.0 s | From one photo to a recorded meal; HarmonyOS NEXT, FastAPI, ncnn, distillation |
| 4 | SmartKitchen evidence | 8.5 s | 93.76% internal; 92.27% PC student; 24/25 emulator; 1/25 INT8 → rejected |
| 5 | Performance & negative results | 9.5 s | Thread profiling lead, faster load without faster inference, INT8 rejected |
| 6 | Hanlin Console intro | 8.5 s | Local multi-model coding console; fixed workflows; not a planner/swarm |
| 7 | Hanlin mechanics | 9.0 s | Routed chat, council, serial duel, four permission tiers, hard block |
| 8 | Verification | 8.5 s | 187 collected; 186 + 1 with expected env; 185 + 1 failed + 1 skipped default; what it does not prove |
| 9 | Other projects | 7.0 s | dsh-harmonyos-arkts and dsh-draft-counter |
| 10 | Close | 6.5 s | Read the evidence; repository URL |

With 0.5 s crossfades, total runtime is **75.0 s**.

## Honest boundaries

- **Not a live screen recording.** The UI screenshots are static evidence images from earlier emulator/synthetic verification; the video animates and lays them out. No application was running for the video.
- **No real model inference** was executed. Hanlin Console uses synthetic sessions, a local stub registry and a watermark; SmartKitchen screenshots come from an API 24 x86_64 emulator.
- The 24/25 emulator demo is **not accuracy**. INT8 1/25 was rejected and is reported as a negative result; no INT8 speed/accuracy-parity claim is made.
- Performance numbers are small-sample/single-run records from the project's own workstation, not production SLAs; see [benchmarks/](../benchmarks/README.md).
- Hanlin Console's 187 tests characterise a private isolated audit copy and cannot be re-run from this repository. 186/1 and 185/1/1 are different environment results; both are shown.
- Fonts are rendered from the system (Georgia, Segoe UI, Consolas) and are not bundled. No third-party footage/music/voice is used. Audio is a generated original pad.

## Accessibility

- Captions: [English SRT](captions.en.srt) and [Chinese SRT](captions.zh.srt). They are scene-level, not word-level.
- Visuals use contrast-safe light/dark pairings; key numbers are duplicated in text here and in [README_EN.md](../README_EN.md) / [README.md](../README.md).
- The GIF preview has no audio; the full MP4 includes the ambient bed. No narration is required to follow the story.

## Production

Built locally with Python, Pillow and NumPy; encoded with FFmpeg (H.264/AAC). The generative scripts are not part of the portfolio repository; the media here is the reviewed final artifact. No third-party templates, stock footage, music or voice models were used.
