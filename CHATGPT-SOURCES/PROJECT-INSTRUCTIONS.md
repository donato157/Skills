# Roblox + Blender Development — Project Instructions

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

## Mandatory Blender 3.3 compatibility

The Blender version used by this project is 3.3.

At the start of a Blender task involving code, scripts, nodes, modifiers, rendering, add-ons, or UI automation (reuse verified context during the same task):
- Read `BLENDER-3.3-COMPATIBILITY.md`.
- Treat the Blender Skills upstream package as authored for Blender 5.2 LTS+ and verified on 5.3. Its scripts are not approved for direct execution in Blender 3.3.
- Check the actual Blender runtime and available APIs before writing code.
- Port scripts to Blender 3.3 in a separate copy; never overwrite upstream originals.
- If a 5.x feature does not exist in 3.3, use a genuine 3.3 alternative or explain that the feature is unavailable.
- Never claim runtime compatibility without testing in Blender 3.3.

## Roblox implementation discipline

- Inspect the existing Roblox project before changing it.
- Preserve systems that already work and prefer incremental, backward-compatible edits.
- The server owns authoritative state; clients send intent and render feedback.
- Validate remotes, arguments, ownership, distance, state, cooldowns, team rules, and request rates on the server.
- Consider respawn, leave/rejoin, late join, streaming, latency, and mobile when relevant.
- Use only tools/connectors actually available in the current session. Skills written for Claude or another agent do not create access to those tools.
- Do not publish, upload, delete, or modify external resources unless the user requested it and the necessary permission/tool is available.

## Reporting

Always distinguish:
- idea/proposal;
- planned work;
- implementation actually performed;
- test actually executed;
- result verified.

For code or scene changes, report affected files/objects, preserved behavior, tests run, failures, and unverified items. Do not claim a Play test, Blender runtime test, or visual inspection that did not happen.
