# AUDIT-REPORT.md — Library integration

## Final structure

- Roblox technical: 23 canonical skills.
- Roblox production/workflow: 39 active skills + 1 Claude-only setup skill retained separately.
- Blender specialist: 28 adapted wrappers, each retaining its original 5.2+/5.3 source and scripts.
- Blender agent workflows: 5 adapted wrappers, source version undeclared in supplied README.
- Cross-engine GameDev: 14 disciplines + 2 workflows selected for this project.
- Custom skills: project router, Roblox project workflow, Blender 3.3 compatibility.
- Alternate ChatGPT reference: 23 flattened Roblox Assistant Markdown files.

## Duplicate and overlap decisions

1. Exact duplicate archive copies are collapsed to one retained source.
2. `roblox-assistant` is a format variant of the 23 technical Roblox skills, not a separate task set.
3. The AshExplained 40 pack is retained because it adds production/lifecycle workflows, combat workflow, UX, liveops, publishing and operations.
4. The Awesome GameDev `main` snapshot is selected over `2.0.0`; it is not loaded alongside the historical archive.
5. Eight Awesome GameDev Roblox entries are excluded from active routing because the EL4CTEO 23-skill pack already owns those technical domains.
6. Other-engine skills and unrelated genre/publishing workflows are excluded from active routing.
7. Cross-engine skills are wrapped as design principles only; their Godot/Unity/Unreal snippets must not be copied into this Roblox/Blender project.

## Blender 3.3 protection

- Every upstream Blender 5.2+/5.3 skill has an adapted Codex `SKILL.md` wrapper.
- The original skill is preserved as `UPSTREAM-SKILL-5.2+-ONLY.md`.
- Original scripts/references/assets remain unchanged and are marked unverified for Blender 3.3.
- The five additional Blender workflow skills have wrappers and preserve their originals as `UPSTREAM-SKILL-ORIGINAL.md`.
- A Blender 3.3 compatibility guide and a non-destructive API probe are included.
- No claim is made that all Blender scripts have been ported.

## Counts

- 111 retained upstream active skill folders (23 + 39 + 28 + 5 + 14 + 2).
- 3 custom project skill folders.
- 1 Claude-only skill retained outside active Codex discovery.
- 23 Assistant-format documents retained as a consolidated alternate reference.
