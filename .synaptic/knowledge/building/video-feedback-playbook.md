---
description: "Audio-first, <0.1%-frame video ingestion playbook for Bedrock playtest recordings and in-video QR diagnostics"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, diagnostics, feedback, android]
---

# Video Feedback & Diagnostics Playbook

Turn a short narrated Android/phone screen recording into actionable bug reports, UX feel notes, and bit-exact telemetry while inspecting **less than 0.1% of its frames**.

## Why this works (measured on real 120 fps recordings)
- A 3-minute 120 fps screen recording contains **~21,600 frames**. Sending raw video frames wastes huge context and still misses subtle text or QR payloads.
- Extracting **mono 16 kHz audio** (`~250 KB/min`, ~750 KB for 3 min) + **5–10 surgical PNG frames** gives 100% of the player's spoken feel/UX feedback plus exact screenshots and decoded QR telemetry at a fraction of the token cost.
- Spoken narration tells you **where** to look (timestamps) and **what felt wrong** (input lag, mis-taps, readability), while QR frames carry exact engine state without Android clipboard/file-export friction.

## Playtester recording checklist (30–180 s)
1. **Narrate every tap and expectation** ("tapping the top HUD button now — nothing happens", "scrolling to Zoom — feels crisp").
2. **Hold visual bugs still for ~1 second** (HUD misalignment, missing icon, overlapping labels, map edge gap).
3. **End with a 3-screen diagnostic flash (~1.5 s each):** open Diagnostics → `QR 1/2` → `QR 2/2` → `Screenshot Card` (especially page 2 when warnings > 0).
4. **For lag, flicker, or timing bugs:** turn on `Live HUD Diag` or `Record Bug Clip` before reproducing so frame timing appears right next to the map.
5. **One clip per test round** keeps triage fast and tied to a single build/commit.

## Agent ingestion pipeline (minimum tokens, maximum signal)
1. **Probe duration, resolution, and fps:**
   ```sh
   ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate,codec_type -of default=noprint_wrappers=1 "$VID"
   ```
2. **Extract lightweight mono audio first:**
   ```sh
   ffmpeg -y -v error -i "$VID" -vn -ac 1 -ar 16000 -b:a 32k audio.mp3
   ```
3. **Transcribe/listen to the full audio ONCE before looking at frames.** Build a short timestamped cue sheet:
   - `MM:SS` — bug or feel note
   - `MM:SS` — QR 1/2, QR 2/2, Screenshot Card flashes
4. **Extract ONLY the 5–10 surgical PNG frames matching cue timestamps:**
   ```sh
   ffmpeg -y -v error -ss "$SEC" -i "$VID" -frames:v 1 "$OUT/${NAME}.png"
   ```
   Avoid blind multi-range `.mp4` frame sampling; pull exact cue frames instead.
5. **Decode QR frames offline (~7 ms, bit-exact):**
   ```sh
   uv run --offline --with zxing-cpp --with pillow python3 -c '
   import glob, zxingcpp
   from PIL import Image
   for p in sorted(glob.glob(f"{OUT}/*.png")):
       res = zxingcpp.read_barcodes(Image.open(p))
       if res: print(p, [r.text for r in res])
   '
   ```
6. **Inspect only key PNGs:** use `medium` resolution for layout/menu sanity, `high` only for pixel alignment (bezels, fonts, overlaps) and readable Screenshot Card error text.

## What to extract into the round summary
- **Decoded telemetry:** `QR 1/2` (`dim`, `pos`, `eng`, `proj`, `avg`/`p95`/`max` ms, `pace`, `ui` DDUI flags, `fr`) and `QR 2/2` (`sp`, `wild`, `prot`, `zoo`, `fail`, `zerr`, `W`, `w`, `why`).
- **Full warning text** from Screenshot Card page 2 when `W > 0` (QR carries short tags only).
- **Verified bugs vs subjective feel:** separate proven defects (broken button, unreadable text, missing entity) from UX tuning ideas (font size, wheel ergonomics, gesture accidental triggers).
- **Accidental discoveries:** actionbar messages, touch-control overlaps, and frame-timing spikes caught in background frames.

## Diagnostic synergy roadmap
Design future diagnostic views specifically for narrated clips:
- **1-tap `Record Bug Clip`:** turns on compact live telemetry strip (frame ms, active mode, last action/event, last warning tag) and closes the menu immediately.
- **QR + Warning Card pairing:** keep QR payloads <=220 B for instant offline decode while Screenshot Card page 2 displays full truncated-free error messages for the 1.5 s flash.
- **Tap/event breadcrumb:** optionally print the last 1–2 scripted input events (e.g. `slot9`, `gest:down`, `fill:cancel`) so recordings immediately prove whether an input reached script or died in JSON UI.
- **Event bookmarking:** store the first-seen timestamp and exact error message per warning tag so long sessions never overwrite the root cause.

What a recording proves and what it does not: [testing](testing.md). Results go to the [game tests](../../playgrounds/T3-game-tests/tasks.md).
