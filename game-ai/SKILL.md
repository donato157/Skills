---
name: game-ai
description: Roblox/Blender project adapter. Designs engine-neutral enemy and NPC AI: picks FSM, behavior tree, utility or GOAP, and builds perception, steering and A* pathfinding. Use for patrol and chase, "find a path to the player", agents stuck on corners or AI that sees through walls. Not for BT or utility code (`ai-behavior-trees-utility-ai`), Unreal AI (`unreal-beha
---

# Project adapter — Roblox / Blender

The original cross-engine guidance is preserved in `UPSTREAM-SKILL-ENGINE-NEUTRAL-ORIGINAL.md`.

Use this skill for its engine-neutral design principles, decision frameworks, evaluation criteria, and workflow. Do **not** copy Godot, Unity, Unreal, or other-engine API snippets into this Roblox/Blender project.

- For Roblox implementation, pair the design guidance with the relevant `roblox-*` technical skill.
- For Blender implementation, load `blender-33-compatibility` and obey the Blender 3.3 compatibility guide.
- If the upstream text gives an engine-specific example, translate the concept instead of pretending that API exists in Roblox or Blender.
- Read only the references needed for the current task.
