<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-dia.svg">
  <img src="assets/hero-noche.svg" width="100%" alt="Agent Workshop Skills · Open handbook under the moon">
</picture>

# Agent Workshop Skills

[Español](README.es.md)

**Six skills that make a coding agent show its work.**

Ask your agent to check an edit, inspect a script or save a Git snapshot. In this blind review, two simulated readers pick the shape with more painted pixels. Both choose B, the square.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/demo-dia.svg">
  <img src="assets/demo-noche.svg" width="100%" alt="review a tool → take a git snapshot → compare two views blind">
</picture>

```text
reader=1 frame=0 full=B
reader=2 frame=0 full=B
```

## What’s inside

| Skill | When to use it | What you get |
| --- | --- | --- |
| [blind-review](blind-review/SKILL.md) | Two versions differ in one area | A pixel count and decoded votes |
| [model-3d](model-3d/SKILL.md) | You need to check a mesh before rigging | Silhouette comparisons and a joint bend check |
| [preview-clip](preview-clip/SKILL.md) | You want to compare two shots on a phone | A silent vertical video |
| [inspect-skill](inspect-skill/SKILL.md) | You’re considering a third-party skill | A list of actions to review |
| [forge-skill](forge-skill/SKILL.md) | Your team keeps repeating a mistake | A checked guide in two languages |
| [git-snapshot](git-snapshot/SKILL.md) | You want to save unfinished work | A local branch that leaves HEAD and the index intact |

## Install a skill

Read the instructions and scripts first. Copy the whole `blind-review` folder into your project under [.claude/skills/](https://code.claude.com/docs/en/skills) for Claude Code or [.agents/skills/](https://developers.openai.com/codex/skills/) for Codex. For another agent, use its skills directory or open [SKILL.md](blind-review/SKILL.md) directly. Keep the helper scripts beside it.

Open the project in a new session and ask the agent to use `blind-review` on two images. To try the example yourself, follow the steps below.

## Quick start

From the project root, create and activate a local environment with Python 3.11.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS (bash, zsh)**

```sh
python3.11 -m venv .venv
source .venv/bin/activate
```

In the same terminal, run

```sh
python -m pip install -r requirements.txt
python examples/demo.py trial
```

Use a fresh `trial` directory. Check that `outside=0` in the full output. It means no pixel changed outside the review area. Identical pairs should tie. Inspect the [circle](examples/circle.png), [square](examples/square.png) and [decoded votes](examples/output.txt).

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-dia.svg">
  <img src="assets/divider-noche.svg" width="100%" alt="">
</picture>

## How it works

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/flow-dia.svg">
  <img src="assets/flow-noche.svg" width="100%" alt="review → snapshot → compare">
</picture>

Keep the answer key in `trial/private`. Give each reader only one folder under `trial/deliveries`. The full image and enlarged crop are two views of one judgment. Use the individual guides below from their own directories. Run any helper with `--help` before choosing inputs.

## Limits and tests

The demo tests ballot handling, not human preference. The scanner can miss hidden behavior. Mesh integration needs Blender 4.3+. Video needs FFmpeg and ffprobe 6+ with libx264 and drawbox. The video test skips when tools are absent. Snapshot creation needs Git 2.40+ and explicit permission to write a local branch. Its unit test simulates Git.

```sh
python -B -m unittest -v
```

## Next steps

Start with the blind review dry run. Repeat with one missing vote and confirm the decoder rejects the ballot.

## License

[MIT](LICENSE) · BrierStudios · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)
