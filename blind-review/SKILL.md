---
name: blind-review
description: Use when two images or clips differ in one region and independent readers need a blind comparison.
---

# blind-review

Choose an inclusive box before looking at results. Use sources from the same processing stage. Run `python scripts/review.py prepare a.png b.png key batches --box 26 16 73 63`. For constant-rate clips use `--start` for B and `--count` for the sample length. Fix timing or color mismatches if pixels outside the box differ.

Keep the key private. Check for visual clues. Give one anonymous folder to each reader. After both complete votes.json run `python scripts/review.py decode key batches`. Replace incomplete ballots. Report ties and order conflicts. Full views and crops belong to one reader.

## Run a controlled round

Use the same composition and two people who did not make either version. Set a question before preparing files, for example “Which outline reads as a closed shape at normal size?” A different scene or camera invalidates that question.

1. Start A at frame zero. Count B from zero too. For video use FFmpeg and ffprobe 6+ with matching constant rates. B is scaled to A by nearest neighbor and decoded with BT.709. With PNG keep the defaults. Coordinates are left, top, right, bottom in A. Never expand the box to hide a mismatch.
2. Check every requested frame. Sampling happens only after the outside region passes. Up to three changed frames supply a full view and a 4× crop, each in both orders. Two identical-pair controls appear twice each. The key records frame indices and orders.
3. Give each reader only their own random directory. Hide source names, key, dates, hypothesis and the other ballot. Ask for left, right or tie on every strip. Record a separate explanation of what reads clearly. Leave filenames unchanged.
4. Decode only after both ballots return. An omitted strip or missed control invalidates the ballot. Repeat with a fresh reader and new folders. A preference that flips with order is a conflict. Report each reader separately. Require two consistent approvals before recommending a replacement. Publication is a separate decision.

## Dry run

From the project root run `python examples/demo.py trial` on a new path. A circle and square share the same bounds. Expect 500 changed pixels, zero outside and eight strips per reader. The simulated readers count painted pixels, so both select B and tie on identical images. Inspect trial/private/key.json only as coordinator. Try removing one answer and run `python blind-review/scripts/review.py decode trial/private trial/deliveries`. Expect rejection.

## Origin

In a lighting comparison, compression noise identified one candidate before the reader saw the intended change. A second clue came from storing the key beside the strips. Equal processing and separate deliveries remove those clues. The synthetic trial tests the procedure and cannot predict taste.
