# Project-wide agent instructions — Roblox + Blender

## Mandatory skill preflight

Before every task:
1. Read `SKILLS-ROUTER.md` and `SKILLS-CATALOG.md`.
2. Identify the task domain: Roblox implementation, Roblox production/design, Blender asset work, or cross-engine game-design principles.
3. Select the smallest non-redundant set of skills: one primary skill plus only necessary companions.
4. Read each selected `SKILL.md` completely and then the relevant references.
5. If a selected skill points to an upstream file, read it as specified by its project adapter.
6. Report the selected skills briefly. If a source or reference is inaccessible, say so; do not claim to have read it.
7. Do not load all skills on every request.

## Blender 3.3 hard gate

The project's Blender version is 3.3. Before any Blender code, UI automation, or script execution:
- Load `blender-33-compatibility`.
- Read `BLENDER-3.3-COMPATIBILITY.md`.
- Probe the actual running Blender version and API.
- Treat every script from the upstream Blender 5.2+/5.3 pack as unverified and not directly executable.
- Port code into a separate `ported/blender-3.3/` copy; never overwrite upstream source scripts.
- If an API or feature is absent, use a real 3.3 alternative or explain the limitation.
- No destructive operations without a backup.

## Roblox tool and source discipline

- Use the 23-skill EL4CTEO Roblox technical pack as the canonical technical reference for Luau, networking, security, DataStores, physics, Studio MCP, testing, and related APIs.
- Use the AshExplained 40-skill pack for Roblox lifecycle, combat-specific workflows, UX, production, liveops, publishing, compliance, and operations.
- Assistant-formatted 23-file docs are a consolidated ChatGPT reference edition, not 23 additional skills. Use them as a convenient long-form reference; prefer the canonical technical pack if there is a discrepancy in API/version claims.
- Instructions written for Claude or another agent must be translated to tools actually available in this session. Never invent tool names or assume a project tracker, local shell, or Studio connection exists.
- The server owns authoritative gameplay state. The client sends intent; the server validates and decides damage, cooldowns, resources, ownership, and rewards.
- Preserve existing working systems. Inspect before modifying.
- Separate idea, plan, implementation, test executed, and verified result.
- Never claim a test passed unless it was actually run.

## Cross-engine skill discipline

Cross-engine GameDev skills are for design principles and decision frameworks. Do not copy Godot/Unity/Unreal APIs into Roblox or Blender code. Translate implementation through the relevant engine-specific skill.

## Project context

This is a multiplayer Roblox superhero combat game. Blender is used for 3D asset creation, with Blender 3.3 as the target authoring version. The game should preserve responsive combat, server-side security, good visual presentation, and mobile performance. Treat unconfirmed mechanics and art choices as provisional.

## Repository source locations

Read `README.md` and `REPOSITORY-STATUS.md` to locate actual source files. The project router and catalog describe the complete curated library. Use the adapted skill in `codex/.agents/skills/` for project tasks; use upstream source only for methodology and apply `BLENDER-3.3-COMPATIBILITY.md` directly. Never execute raw Blender 5.x scripts in Blender 3.3. The upstream AGENTS document in the Blender source folder is retained as reference, not as project instructions.
