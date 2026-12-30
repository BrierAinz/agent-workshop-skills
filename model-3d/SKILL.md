---
name: model-3d
description: Use when matching a mesh to reference views or checking topology and joint volume before rigging.
---

# model-3d

Match front, side, back and three-quarter views at one scale. Mark inferred regions. Block bones and masses before details. Save a baseline before bending.

Run `python scripts/silhouette.py ref.png model.png --output diff.png`. Compare the reference to itself first. Expect 1.000 overlap. Positive cells show excess, negative cells show missing volume. Use `--no-fit` to preserve framing.

In Blender 4.3+ run `blender -b --factory-startup --python-exit-code 3 --python scripts/audit_mesh.py -- --selftest`. Replace `--selftest` with `model.blend --bend elbow=110`. Check for open edges and at least 85% retained volume. Confirm the bone appears in the report. Inspect contact frames individually. A clean mesh can still slide.

## Build a testable part

Use this for a deforming character or pose reference. Skip rigid props and flat icons. Separate geometry, projection and paint so a correction to a thumb does not force a new rig.

1. Collect material and anatomy references for the part in progress. Align the turnaround in a T-pose. Flag any view you had to infer.
2. Start with head, hair, eyes and lashes. Continue through hands, arms, legs, feet, clothing, textures and rig. Save a silhouette per view. Compare with the same camera before and after every major edit.
3. Read the grid as percent of reference height. A red area on the overlay indicates excess projected area. Check depth from another angle before removing volume.

| Region | Construction |
|---|---|
| Mouth and eyes | Concentric loops. Guide lip loops toward nose and chin. |
| Knees, elbows, fingers | Three to five loops perpendicular to the bone. Keep the outside of a knuckle broad. Avoid spirals. |
| Hand | Run strips from the back into each finger. Ring the thumb base. |
| Eyes | Recess the white and separate iris and lashes for a graphic look. Use a globe for realistic movement. |
| Hair and clothes | Layer curved locks over a cap. Start clothes as closed forms, then add folds and edge thickness. |

## Bend before joining

Audit each piece and the assembled mesh. Open trusted inputs only. The self-test bends sample arms and compares a ringed joint with a sparse one. Expect SELFTEST OK. The bend uses local X. For an intentional open sheet add `--open Fringe`. Check quads in the source mesh before triangulation. A missing bone can skip the bend, so look for its volume value even after PASS.

Match vertex counts along seams. Show wireframe and shaded front, side and three-quarter views to an independent reader. Test raised arms, sitting, a fist, a blink and a close-up of the open mouth. After three repetitions of the same failure, isolate a smaller part, change references or measure depth.

## Worked grip study

List contact pairs and expected frames. Sample the start, middle, extremes, impact, flight and release. For short gestures inspect every frame. Record frame, pair, signed gap, scale, orientation and relative motion. Subtract the support's displacement in world coordinates before checking screen pixels.

In a practice drawing a fingertip is 0.01 units inside a rod with a palm one unit wide. That is −1%. A working interval of −3% to +0.5% accepts this finger. A thumb at +12% might rest on the index instead. Measure that pair separately. Choose different tolerances for feet and fabric. Distance alone says nothing about force.

Rotate the camera until the thumb clears the index. Paint three skin values, a crease per knuckle, nail and scene light. Count visible nail pixels after the final overlap. A single missing frame warrants checking thickness, layer order and angle. Review full size and enlarged. Keep the surface texture and reflections. Compare both orders under the same color transform with two independent readers and controls. If the framing changed, repeat with matching views. Keep approved art separate.

## Origin

A measured grip still looked open because two digits merged in projection. Checking the final silhouette caught a failure that the distance test could not. The arm fixture exercises one joint and cannot certify a whole character.
