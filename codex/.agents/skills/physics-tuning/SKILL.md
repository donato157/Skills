---
name: physics-tuning
description: Roblox/Blender project adapter. Engine-neutral physics tuning with Godot checks: fixed timestep and interpolation, CCD against tunnelling, damping, solver iterations and collision layer matrices. Use when bodies jitter, fast objects pass through walls or physics feels floaty or wrong. Not for engine physics APIs (`godot-physics`, `unity-physics`, `roblox-physi
---

# Project adapter — Roblox / Blender

The original cross-engine guidance is preserved in `UPSTREAM-SKILL-ENGINE-NEUTRAL-ORIGINAL.md`.

Use this skill for its engine-neutral design principles, decision frameworks, evaluation criteria, and workflow. Do **not** copy Godot, Unity, Unreal, or other-engine API snippets into this Roblox/Blender project.

- For Roblox implementation, pair the design guidance with the relevant `roblox-*` technical skill.
- For Blender implementation, load `blender-33-compatibility` and obey the Blender 3.3 compatibility guide.
- If the upstream text gives an engine-specific example, translate the concept instead of pretending that API exists in Roblox or Blender.
- Read only the references needed for the current task.
