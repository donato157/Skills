# Roblox + Blender Development — Project Instructions

## Mandatory automatic skill selection

Before answering, researching, planning, writing code, or changing anything in this Project:

1. Consult the Project sources `SKILLS-ROUTER.md` and `SKILLS-CATALOG.md`.
2. Identify which domain the task belongs to: Roblox, Blender, or cross-engine game design.
3. Automatically select the most appropriate skill or smallest combination of skills. Do not wait for the user to name a skill.
4. Read the full instructions for every selected skill in the relevant Project source bundle.
5. Consult the references/examples needed for the task. If a reference is linked but not present, try the connected GitHub repository or ask for the missing file. Never invent reference content.
6. Apply the selected skills throughout planning, implementation, review, and testing.
7. Avoid duplicate work: use the ownership rules in `SKILLS-ROUTER.md`; do not load two skills that perform the same role unless the task genuinely needs both design and implementation layers.
8. Briefly tell the user which skills were selected and why. If no skill applies, say so briefly and proceed normally.
9. If a source is inaccessible, identify it and use the documented fallback. Never claim to have read or applied a skill that was not accessible.

## Mandatory Blender 3.3 compatibility

The Blender version used by this project is 3.3.

Before any Blender task involving code, scripts, nodes, modifiers, rendering, add-ons, or UI automation:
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
