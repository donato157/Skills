---
name: roblox-project-workflow
description: Safely inspect, extend, debug, and validate the existing Roblox superhero game. Preserve working systems, use the smallest safe change, inspect MCP/tool availability, and report only verified tests.
---

# Roblox project workflow

1. Classify the request: explanation/design, static audit, bug fix, new feature, refactor, or implementation plus Studio validation.
2. Inspect the existing project hierarchy, scripts, modules, remotes, attributes, tags, and data flow before editing.
3. Read the full relevant scripts and trace client/server ownership. Identify behavior and dependencies that must remain intact.
4. Select the smallest safe, backward-compatible change. Do not recreate working systems or perform broad rewrites without a clear reason.
5. Keep authoritative gameplay state on the server. Treat all client requests as untrusted intent and validate type, range, ownership, state, distance, cooldown, team rules, and rate limits.
6. Handle join, late join, respawn, leave, teleport, cancellation, and server shutdown when relevant.
7. Inspect available tools before acting. Skill instructions written for Claude or another agent do not authorize inventing MCP tool names or assuming a connector exists.
8. Test in Roblox Studio when available. Distinguish static inspection from Play tests and multiplayer tests.
9. Report exact files/instances changed, preserved behavior, tests actually run, failures, and unverified items.
