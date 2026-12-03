---
name: blender-mcp-isolated-sessions
description: Blender 3.3 project adapter. Start and drive your own session-owned Blender MCP instance on a non-default port without touching an already-running Blender or another agent's session. Use when you need Blender MCP but port 9876 is taken, when multiple agents must use Blender concurrently, when you must not disturb a running GUI scene, or when the u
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
