---
name: preview-clip
description: Use when preparing a silent vertical review copy or comparing two constant-rate shots side by side.
---

# preview-clip

Run `python scripts/preview.py a.mp4 review.mp4 --b b.mp4 --start-b 0 --strip strip.png`. Omit B for one shot. Use FFmpeg and ffprobe 6+ with libx264 and drawbox. Both sources need 9:16, matching constant frame rates and known frame counts.

Use fresh paths. Short clips under three seconds loop three times by default. Check the reported frame count, BT.709, H.264, faststart and strip. Keep failed copies out of review.

## Choose the cut

Use this for a short review copy. Keep the master for audio, color grading and delivery. The copy has no audio or chapters. If either input uses a variable frame rate or has no frame count, stop and obtain a suitable source. Keep the original intact.

1. Probe the first video stream with `ffprobe -v error -select_streams v:0 -show_streams a.mp4`. Compare r_frame_rate, avg_frame_rate and nb_frames with B. An offset is a frame number counted from zero. B must cover every frame of A after the offset.
2. For one shot run `python scripts/preview.py a.mp4 solo.mp4 --repeat 1`. For the pair use the command above. A appears on the left. B appears on the right. The repeat value counts total passes. Zero selects the automatic rule.
3. Each view passes through a 270 × 480 grid and a nearest-neighbor enlargement by four. A strip shows up to six consecutive opening frames. Use it to check timing and labels. Use the moving copy to judge the whole gesture.

## Worked check

Take a 24-frame clip at 12 fps and a 30-frame alternative starting at frame 6. With `--start-b 6 --repeat 1` the pair just fits. Expect 24 output frames at 2160 × 1920 and a 3240 × 480 strip. An offset of 7 must fail. Alone, the original defaults to 72 frames at 1080 × 1920.

Require H.264, yuv420p, BT.709 matrix, primaries and transfer, unchanged frame rate and moov before mdat. Stop if verification fails. Pick fresh names before another run. A labeled A/B preview reveals order. Prepare a separate blind round for independent judgment.

## Origin

A short gesture was over before a reader could focus, and a second take had a longer lead-in. Repetition and an explicit frame offset made the comparison repeatable. The check covers file structure and timing, not the artistic decision.
