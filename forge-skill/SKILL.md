---
name: forge-skill
description: Use after a costly or recurring mistake when a short reusable procedure could prevent another occurrence.
---

# forge-skill

Reproduce the failure and save the expected outcome. Search existing skills before adding one. Require a recurring situation, material consequence and a sequence of checks.

Write a trigger, boundaries, example, failure path and origin in both languages. From this folder run `python scripts/validate.py ../blind-review`. Try one valid case, one tempting near miss and the original failure in a fresh context. Record any step that still relies on memory.

## Decide where the fix belongs

Finish the incident first. Verify the fix and distinguish a proven cause from a hypothesis. Then ask three questions.

1. Did the mistake risk work, give a false pass, consume substantial time or recur after correction?
2. Can you name the situation that will precede the next occurrence?
3. Does prevention depend on a sequence of actions that someone must remember?

If any answer is negative, choose a simpler remedy. Put a preference in project feedback. Enforce a deterministic invariant in code with a regression test. Let a harmless typo go. If an existing skill covers the situation, repair it instead of adding another trigger.

## Write the smallest complete procedure

Choose one directory and a matching lowercase hyphenated name. Use SKILL.md and SKILL.es.md. The description must work alone before the failure. State when the procedure applies and where it stops. Use 80–1024 characters on one line. Keep each body within 100 lines.

Include ordered steps, the command that worked, expected observations, a stop condition and a short origin with date and cost where known. Extract delicate or repetitive steps into scripts. Keep personal data and third-party instructions out. A skill cannot grant permission to publish, spend, remove files or bypass safeguards. Leave global configuration and third-party skills alone.

## Worked example

Suppose two reviewers repeatedly favored a cleaner encode. The timing error is fixed. Add a pixel comparison test for out-of-box changes. Keep the human steps in the blind review skill, including how to withhold the key. A useful trigger says “Use before comparing a local edit in matching shots.” A vague “Improve picture quality” gives no moment to act.

Run the validator on a disposable copy. Change its name field and expect a mismatch. Restore it, remove a referenced script and expect a missing-file report. Run the real example again, including the case that failed. From the root use `python -m unittest test_workshop.Workshop.test_skills`. Validation checks structure and selected sensitive patterns. It cannot verify the judgment behind a rule.

Report the skill name, the failure it prevents, what was tested and any untested steps. Leave adoption and retirement to the owner.

## Origin

A repeated mistake survived a written reminder because the reminder appeared after the risky step. Moving the trigger before the decision and replaying the failure makes the lesson testable.
