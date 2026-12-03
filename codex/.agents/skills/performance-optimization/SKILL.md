---
name: performance-optimization
description: Roblox/Blender project adapter. Finds and fixes game frame-rate problems by measurement in Godot, Unity, Unreal or Roblox: CPU- vs GPU-bound, then the biggest fix (draw calls, pooling, GC spikes). Use for low FPS, stutter, a first-use hitch, or requests to optimize or profile. Not for build size (`unity-build-size`), physics jitter (`physics-tuning`) or networ
---

# Project adapter — Roblox / Blender

The original cross-engine guidance is preserved in `UPSTREAM-SKILL-ENGINE-NEUTRAL-ORIGINAL.md`.

Use this skill for its engine-neutral design principles, decision frameworks, evaluation criteria, and workflow. Do **not** copy Godot, Unity, Unreal, or other-engine API snippets into this Roblox/Blender project.

- For Roblox implementation, pair the design guidance with the relevant `roblox-*` technical skill.
- For Blender implementation, load `blender-33-compatibility` and obey the Blender 3.3 compatibility guide.
- If the upstream text gives an engine-specific example, translate the concept instead of pretending that API exists in Roblox or Blender.
- Read only the references needed for the current task.
