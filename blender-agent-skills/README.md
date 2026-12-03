# blender-agent-skills

Feed this repo to your AI agent (Claude Code / Codex / Kimi / etc.) — e.g. copy it into your agent's skills directory or paste an individual SKILL.md — and it can drive Blender like a careful technical artist: spawn isolated Blender MCP sessions, build large procedural scenes in verified stages, gate visual quality against concept targets, author voxel dioramas and export them to the web, and build analytically-verified rigs with baked, scroll-driven render sequences.

Each subdirectory is a self-contained skill. Each `SKILL.md` is a tight router: the method first, then LESSONS LEARNED, a FAILURE CATALOG (symptom → root cause → fix), and BEST PRACTICES. Long code and templates live in each skill's `references/` folder.

## The five skills

| Skill | Use it when |
| --- | --- |
| [`blender-mcp-isolated-sessions/`](blender-mcp-isolated-sessions/SKILL.md) | A Blender MCP session is already running (or another agent owns one) and you need your own session-owned Blender instance on a separate port without disturbing anything |
| [`blender-staged-scene-construction/`](blender-staged-scene-construction/SKILL.md) | Building a large procedural Blender scene that must stay responsive, survive crashes, render in the background, and export a verified GLB |
| [`concept-target-visual-gate/`](concept-target-visual-gate/SKILL.md) | Any visual build (scene, game, render) that must honestly approach a concept image — with fresh-context review, honest ledgers, and screenshot-verified milestones |
| [`voxel-diorama-blender/`](voxel-diorama-blender/SKILL.md) | Authoring a voxel diorama in Blender (batched meshes, palette shading, no z-fighting) and/or exporting the same procedural scene to an interactive web viewer |
| [`blender-rig-verification/`](blender-rig-verification/SKILL.md) | Building an analytic, numerically-verified mechanical rig in Blender, baking it to an editable timeline, and shipping it as a scroll-driven render-sequence website |

## How to install

Copy the whole repo (or just the skills you want) into your agent's skill directory, for example:

```sh
# Claude Code
cp -r blender-agent-skills/* ~/.claude/skills/
# Codex
cp -r blender-agent-skills/* ~/.codex/skills/
# or point your agent at the SKILL.md files directly
```

Everything here is distilled from real project postmortems: exact numbers, exact commands, and the stories of what broke. No source project is included — only the transferable knowledge.

## License

MIT — see [LICENSE](LICENSE).
