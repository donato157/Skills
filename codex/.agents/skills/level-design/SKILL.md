---
name: level-design
description: Roblox/Blender project adapter. Engine-neutral level design with Godot checks: player metrics from the real controller, key and ability gating with a soft-lock check, and pacing. Use when laying out a level or metroidvania gates, or players get lost or a key sits behind its own door. Not for generation (`procedural-gen`), painting tiles (`godot-tilemap`, `unit
---

# Project adapter — Roblox / Blender

The original cross-engine guidance is preserved in `UPSTREAM-SKILL-ENGINE-NEUTRAL-ORIGINAL.md`.

Use this skill for its engine-neutral design principles, decision frameworks, evaluation criteria, and workflow. Do **not** copy Godot, Unity, Unreal, or other-engine API snippets into this Roblox/Blender project.

- For Roblox implementation, pair the design guidance with the relevant `roblox-*` technical skill.
- For Blender implementation, load `blender-33-compatibility` and obey the Blender 3.3 compatibility guide.
- If the upstream text gives an engine-specific example, translate the concept instead of pretending that API exists in Roblox or Blender.
- Read only the references needed for the current task.
