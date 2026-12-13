# Project-wide agent instructions — Roblox + Blender

## Library entry point

When working from this repository, start with `README.md` for the usage guide and directory map. Use `SKILLS-ROUTER.md` and `SKILLS-CATALOG.md` to select the relevant curated `codex/.agents/skills/<skill-name>/SKILL.md` files. Do not treat the reference copies in `sources/` or `CHATGPT-SOURCES/` as additional active skills. For a project installed through `codex/install.ps1`, use the project's installed `.agents/skills/` and local instruction files instead.

## Task-scoped skill selection and execution discipline

A task is a single user objective, not each message, tool call, MCP result, screenshot, or implementation stage. Follow-up messages, tool results, automatic resends, and corrections that continue the same objective belong to the same task.

1. At the start of a substantial technical or design task, consult the relevant sections of the router/catalog (reuse current context when already available). Select the smallest useful set, normally one primary skill and only indispensable companions. Do not load the entire library or a whole consolidated reference bundle.
2. Read the selected SKILL.md files once, plus only necessary references. Record a compact working context: objective, selected skills, loaded references, relevant constraints, and next step. Briefly announce the selection once.
3. Continue executing with that context through all steps, tool responses and user follow-ups. Do not restart preflight, reread unchanged skills, reselect skills, or repeat completed inspections merely because a new message arrived.
4. Reopen only the relevant material when the objective/domain materially changes, a new capability is genuinely needed, instructions changed, essential context is unavailable, or a specific uncertainty cannot be resolved from the current context. Simple questions, status checks and minor corrections do not require a new preflight.
5. Preserve safety and correctness: repeat a runtime probe if the session/file/version changes or evidence becomes stale; validate new APIs before using them. Do not skip necessary verification or invent results.

## Execution and anti-loop rules

- Inspect once, then act. Use actual tool results as evidence; never request another identical screenshot or scene query without a concrete new question or a change to verify.
- Prefer meaningful work batches followed by targeted checks. Take screenshots at useful milestones or to diagnose a specific visual issue, not after every tiny edit.
- Consume an MCP result only once. Ignore automatic duplicate resends; do not repeat a mutation unless its previous outcome is known and a retry is necessary.
- If a check fails, identify the cause and change the approach. After two equivalent attempts without new evidence, stop repeating that operation; use a different safe approach or report the blocker and complete independent work.
- Provide concise progress updates during lengthy work; do not spend extended time silently rereading documentation or re-planning. Finish the requested objective, report what actually changed and was tested, and identify any remaining uncertainty. Do not declare success solely to end a loop.

## Blender 3.3 hard gate

The project's Blender version is 3.3. At the start of a Blender task involving code, UI automation, or script execution (reuse verified context during the same task):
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
