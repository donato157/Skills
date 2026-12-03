---
name: blender-rig-verification
description: Blender 3.3 project adapter. Build an analytically-defined, numerically-verified mechanical rig in Blender (constant-arclength folds, rigid linkages, constant-length cables), bake the scripted choreography into an editable shape-key timeline, validate the bake by independent re-render, and ship it as a scroll-driven render-sequence website. Use fo
---

# Project adapter — Blender 3.3

The upstream skill is preserved in `UPSTREAM-SKILL-ORIGINAL.md`. Its README does not declare a minimum Blender version. Do not assume its code or MCP bootstrap works on Blender 3.3.

Before using it:
1. Read `blender-33-compatibility` and `BLENDER-3.3-COMPATIBILITY.md`.
2. Read `UPSTREAM-SKILL-ORIGINAL.md` and only the references needed for this task.
3. Check the actual Blender version, installed add-ons, and available MCP tools.
4. Port and test scripts separately before running them on the user's project.
5. Do not start another Blender process, change ports, close sessions, or alter a running scene unless the task requires it and the user has authorized that operation.

Use this skill only for its specific scope; do not let it replace ordinary character, asset, or scene workflows.
