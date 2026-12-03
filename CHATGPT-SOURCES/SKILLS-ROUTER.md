# SKILLS-ROUTER.md — Roblox + Blender Project

## 1. Global selection protocol

A task is a single user objective, not each message, tool call, MCP result, screenshot, or implementation stage. Follow-up messages, tool results, automatic resends, and corrections that continue the same objective belong to the same task.

1. At the start of a substantial technical or design task, consult the relevant sections of the router/catalog (reuse current context when already available). Select the smallest useful set, normally one primary skill and only indispensable companions. Do not load the entire library or a whole consolidated reference bundle.
2. Read the selected SKILL.md files once, plus only necessary references. Record a compact working context: objective, selected skills, loaded references, relevant constraints, and next step. Briefly announce the selection once.
3. Continue executing with that context through all steps, tool responses and user follow-ups. Do not restart preflight, reread unchanged skills, reselect skills, or repeat completed inspections merely because a new message arrived.
4. Reopen only the relevant material when the objective/domain materially changes, a new capability is genuinely needed, instructions changed, essential context is unavailable, or a specific uncertainty cannot be resolved from the current context. Simple questions, status checks and minor corrections do not require a new preflight.
5. Preserve safety and correctness: repeat a runtime probe if the session/file/version changes or evidence becomes stale; validate new APIs before using them. Do not skip necessary verification or invent results.

### Execution and anti-loop rules

- Inspect once, then act. Use actual tool results as evidence; never request another identical screenshot or scene query without a concrete new question or a change to verify.
- Prefer meaningful work batches followed by targeted checks. Take screenshots at useful milestones or to diagnose a specific visual issue, not after every tiny edit.
- Consume an MCP result only once. Ignore automatic duplicate resends; do not repeat a mutation unless its previous outcome is known and a retry is necessary.
- If a check fails, identify the cause and change the approach. After two equivalent attempts without new evidence, stop repeating that operation; use a different safe approach or report the blocker and complete independent work.
- Provide concise progress updates during lengthy work; do not spend extended time silently rereading documentation or re-planning. Finish the requested objective, report what actually changed and was tested, and identify any remaining uncertainty. Do not declare success solely to end a loop.

## 2. Source priority

### Roblox
- **Technical implementation:** EL4CTEO `roblox-skills` 23-skill Agent Skills pack is the canonical API/code reference (Roblox Studio 0.748 / November 2026 in its supplied README).
- **Production and workflow:** AshExplained 40-skill pack owns lifecycle, concept-to-launch workflow, combat-specific workflow, UX, production, liveops, publishing and operations.
- **ChatGPT long-form edition:** the 23 `roblox-assistant-skills` Markdown files are a flattened Assistant-oriented edition of the EL4CTEO 23 skills, with longer content and references consolidated. They are not 23 additional tasks. Use them as a convenient full reference in ChatGPT; if they conflict with the canonical Agent Skills pack, prefer the canonical technical/API guidance.
- **Cross-engine disciplines:** use only design principles; translate implementation through Roblox-specific skills.

### Blender
- The 28-skill `blender-skills` upstream package requires Blender 5.2 LTS+ and was verified on 5.3. In this project it is a methodology/reference source only until each script/API is ported.
- The five `blender-agent-skills` have no minimum Blender version declared in the supplied README; inspect and test before use.
- The adapted Blender wrappers in `.agents/skills` force the 3.3 compatibility gate.

## 3. Roblox task routing

| User task | Primary skill | Load companions only when needed |
|---|---|---|
| Broad project roadmap, continue development, idea-to-launch | `roblox-game-development-lifecycle` | `roblox-to-prd`, `roblox-to-issues`, `roblox-triage`, `roblox-liveops-roadmap` |
| Game concept or core loop | `roblox-game-ideas` | `roblox-genre-patterns`, `game-feel`, `game-ui-ux` |
| Combat, combos, abilities, hit detection | `roblox-combat-systems` | `roblox-networking`, `roblox-security`, `roblox-characters-animation`, `roblox-testing`; add `game-feel` for impact/juice |
| General gameplay systems not specifically combat | `roblox-game-systems` | `roblox-architecture`, `roblox-networking`, `roblox-security`, `roblox-data-stores` as relevant |
| Luau architecture / module boundaries | `roblox-architecture` | `roblox-luau`; use `roblox-luau-architecture` only if its workflow adds a distinct Studio refactor step |
| Networking / remotes / replication | `roblox-networking` | `roblox-security`, `roblox-physics` if ownership/forces are involved |
| Exploit/security audit | `roblox-security` | `roblox-security-economy` for economy/dupe/purchase abuse; `roblox-creator-store-security-audit` for imported third-party assets |
| Data persistence / DataStores | `roblox-data-stores` | `roblox-datastore-persistence` only for migration, save lifecycle, rollback or persistence workflow |
| NPC behaviour | `roblox-npc-ai` | `game-ai` to choose an AI architecture; `ai-behavior-trees-utility-ai` only when implementing BT/utility; `roblox-physics` for physical movement |
| Character lifecycle, rigs, runtime animation | `roblox-characters-animation` | `roblox-audio` or `roblox-animation-audio-feedback` for feedback; Blender rigging/animation only for authoring assets |
| Input and controls | `roblox-input` | `input-systems` for engine-neutral design; `roblox-game-ux` and `roblox-mobile-playtest` for touch/mobile usability |
| HUD, menus, shops, settings | `roblox-game-ux` for UX design or `roblox-ui-implementation` for build workflow | `roblox-ui` for API, `game-ui-ux` for general layout/accessibility, `roblox-mobile-playtest` for device QA |
| Level/map layout and combat flow | `roblox-world-level-design` | `level-design` for pacing/metrics; `roblox-world-building` for Roblox terrain/instances; Blender environment skills for source assets |
| Roblox world/terrain construction | `roblox-world-building` | `roblox-asset-pipeline`, `roblox-performance` and Blender export/QA if importing assets |
| Animation/VFX/SFX combat feedback | `roblox-animation-audio-feedback` | `roblox-characters-animation`, `roblox-audio`, `game-feel`; avoid loading these if only a single API call is needed |
| Roblox asset import/upload | `roblox-asset-pipeline` | `blender-export-pipelines`, `blender-asset-qa`, `roblox-creator-store-security-audit` for third-party assets |
| Performance audit | `roblox-performance` | `roblox-performance-optimization` for scene-analysis workflow; `performance-optimization` for CPU/GPU profiling concepts |
| Bug investigation/fix | `roblox-debugging-bugfix` | `roblox-code-review` for static review, `roblox-testing` for tests, `roblox-studio-mcp`/`roblox-studio-workflow` only if Studio tools are available |
| Automated tests / Playtest | `roblox-testing` for technical tests | `roblox-playtest-qa` for player experience; `roblox-mobile-playtest` for mobile/tablet |
| Economy and progression balance | `roblox-economy-balancing` | `roblox-quest-progression-systems`, `roblox-retention-monetization`; `roblox-data-stores` for persistence |
| Purchases / passes / developer products | `roblox-monetization` for platform implementation | `roblox-monetization-optimization` for offer/pricing design; `roblox-security-economy` for receipts and abuse prevention |
| Retention and live operations | `roblox-retention-monetization` or `roblox-liveops-roadmap` according to task | `roblox-analytics-instrumentation` for event design; `roblox-analytics-liveops` for implementation/measurement |
| Analytics and telemetry | `roblox-analytics-liveops` for Roblox implementation | `roblox-analytics-instrumentation` for event taxonomy and funnel design |
| Social / parties / trading / clans | `roblox-social-systems` | `roblox-security-economy`, `roblox-text-chat`, `roblox-policy-compliance` as relevant |
| Text chat / moderation-sensitive messaging | `roblox-text-chat` | `roblox-policy-compliance`, `roblox-localization-accessibility` |
| Publishing and discovery page | `roblox-publishing-discovery` | `roblox-policy-compliance`, `roblox-release-operations`, `roblox-growth-marketing` |
| Release, smoke tests, rollback | `roblox-release-operations` | `roblox-playtest-qa`, `roblox-policy-compliance`, `roblox-admin-tools-observability` |
| Community and player feedback | `roblox-community-ops` | `roblox-liveops-roadmap`, `roblox-analytics-liveops` |
| Write/update GDD or feature docs | `game-docs` | `roblox-to-prd`; use `roblox-to-issues` only when slicing a spec into buildable tasks |
| Prototype a single design question | `prototype-fast` | Relevant Roblox implementation skill; keep prototype code clearly disposable |

### Roblox overlap ownership rules

- `roblox-combat-systems` owns combat feature workflow; `roblox-game-systems` owns general non-combat system recipes.
- `roblox-architecture` + `roblox-luau` are the technical architecture/code owners. `roblox-luau-architecture` is supplemental workflow, not a second architecture authority.
- `roblox-data-stores` owns DataStore API and persistence code. `roblox-datastore-persistence` is supplemental for lifecycle/migration/rollback workflow.
- `roblox-networking` owns remotes/replication. `roblox-security` owns threat validation; economy-specific abuse belongs to `roblox-security-economy`.
- `roblox-characters-animation` owns Roblox runtime rig/animation; Blender rigging/animation owns authoring/export in Blender.
- `roblox-ui` owns Roblox UI API; `roblox-game-ux` owns Roblox UX decisions; `game-ui-ux` contributes general design principles only.
- `roblox-world-level-design` owns level layout/flow; `roblox-world-building` owns Roblox world implementation.
- `roblox-performance` owns Roblox profiling/API; generic `performance-optimization` is only a conceptual companion.
- `roblox-analytics-liveops` owns Roblox analytics implementation; `roblox-analytics-instrumentation` owns event taxonomy/funnel design.
- `roblox-studio-mcp` describes MCP/tooling; `roblox-studio-workflow` describes safe task workflow. Use only when the relevant tools are actually connected.

## 4. Blender task routing (always load compatibility first)

| User task | Primary skill | Companion skills |
|---|---|---|
| Any Blender task | `blender-33-compatibility` | `blender-core` adapted wrapper |
| Organize/audit a .blend scene | `blender-scene-setup` | `blender-asset-qa` |
| Hard-surface props, doors, panels, tech parts | `blender-hardsurface-modeling` | `blender-scene-setup`, `blender-asset-qa`, `blender-game-optimization` if game-bound |
| Organic sculpt/character/creature | `blender-sculpting` | `blender-retopology-uv`, `blender-pbr-materials`, `blender-character-rigging` as needed |
| Character rig/skin weights | `blender-character-rigging` | `blender-animation`, `blender-facial-shapekeys` if facial, `blender-asset-qa` |
| Animation clips, keyframes, retarget | `blender-animation` | `blender-character-rigging`, `blender-export-pipelines`, `blender-asset-qa` |
| Face shapes / visemes | `blender-facial-shapekeys` | `blender-character-rigging`, `blender-animation`, `blender-export-pipelines` |
| Clothing / armor / layered outfit | `blender-clothing` | `blender-character-rigging`, `blender-asset-qa`, `blender-game-optimization` |
| Hair/fur | `blender-hair-grooming` | `blender-character-rigging`, `blender-pbr-materials`; use 3.3 hair/particle/curve options, not 5.2 hair dynamics |
| UV / retopology | `blender-retopology-uv` | `blender-texture-baking`, `blender-game-optimization`, `blender-asset-qa` |
| PBR materials | `blender-pbr-materials` | `blender-texturing`, `blender-texture-baking`, `blender-lighting-lookdev` |
| Procedural geometry | `blender-geometry-nodes` | `blender-environment-kits`; restrict to 3.3-supported nodes and sockets |
| Modular environment / terrain / scatter | `blender-environment-kits` | `blender-geometry-nodes`, `blender-game-optimization`, `blender-asset-qa` |
| Lighting / presentation / turntable | `blender-lighting-lookdev` | `blender-rendering`; use Filmic/Standard, not AgX |
| Toon/anime look / outlines | `blender-stylized-npr` | `blender-pbr-materials`, `blender-lighting-lookdev`, `blender-asset-qa` |
| Bake textures | `blender-texture-baking` | `blender-pbr-materials`, `blender-retopology-uv` |
| Optimize game asset | `blender-game-optimization` | `blender-asset-qa`, `blender-export-pipelines` |
| Export to Roblox | `blender-export-pipelines` | `blender-game-optimization`, `blender-asset-qa`, `roblox-asset-pipeline` |
| Rain/snow/weather | `blender-weather-fx` | `blender-time-of-day`, `blender-lighting-lookdev`; adapt Geometry Nodes to 3.3 |
| Day/night/fog/mood | `blender-time-of-day` | `blender-lighting-lookdev`, `blender-rendering`; use 3.3 sky and color management |
| Cloth/rigid body/fluid | `blender-simulation` | `blender-asset-qa`; use classic 3.3 systems, not 5.2 node dynamics |
| Batch conversion/pipeline | `blender-pipeline-automation` | `blender-core`; verify executable and every script |
| Add-on development | `blender-addon-development` | use Blender 3.3 legacy `bl_info`, not extension manifest |
| Video editing / tracking | `blender-video-editing` | `blender-rendering`; port VSE/compositor code |
| Any mesh/asset completion gate | `blender-asset-qa` | numeric and visual review; do not run upstream QA scripts unported |
| Full end-to-end asset playbook | `blender-workflow-recipes` | load only the stages relevant to the asset; adapt every 5.3 step |
| Large procedural scene | `blender-staged-scene-construction` | `concept-target-visual-gate`, `blender-asset-qa`; inspect scripts and Blender version |
| Compare scene against concept | `concept-target-visual-gate` | relevant modeling/lighting skills |
| Voxel/isometric art | `voxel-diorama-blender` | `blender-game-optimization`, `blender-asset-qa`; only when requested |
| Mechanical rig with numerical proof | `blender-rig-verification` | `blender-animation`; only for this specialized use |
| Separate Blender MCP process | `blender-mcp-isolated-sessions` | only when explicitly needed and authorized; never as a default |

## 5. Cross-engine disciplines — design layer only

- `game-feel`: hit-stop, shake, easing, knockback and feedback design; pair with Roblox feedback implementation.
- `camera-systems`: follow/orbit/third-person camera design; translate implementation to Roblox.
- `game-ai`: select FSM/BT/utility/GOAP and perception/pathfinding approach; pair with `roblox-npc-ai`.
- `ai-behavior-trees-utility-ai`: only if implementing behavior trees or utility scoring; not a second AI architecture router.
- `audio-design`: mix/adaptive music/SFX principles; pair with `roblox-audio`.
- `input-systems`: input architecture, buffering and remapping principles; pair with `roblox-input`.
- `game-ui-ux`: layout, focus, safe areas, accessibility; pair with `roblox-ui`.
- `level-design`: gameplay pacing, metrics and gates; pair with Roblox world/level design.
- `physics-tuning`: general physics feel; pair with `roblox-physics`.
- `procedural-gen`: seeded generation principles; implementation via Blender 3.3 or Roblox-specific code.
- `create-game-assets`: style guide and asset-family consistency; implementation via Blender/Roblox asset pipeline.
- `dialogue-systems`: NPC dialogue/branching only when requested.
- `shader-programming`: shader math and visual concepts only; do not assume Roblox accepts arbitrary GLSL/HLSL.
- `performance-optimization`: measurement principles only; Roblox implementation via `roblox-performance`.
- `game-docs`: GDD and feature docs.
- `prototype-fast`: throwaway prototype only to answer one design question.

## 6. Never route to unrelated engines by default

The Awesome GameDev package also contains Godot, Unity, Unreal, Ebitengine, Defold, LÖVE, pygame, Phaser, PixiJS, three.js and genre-specific skills. They are not part of this Roblox/Blender project's active routing set. Do not load or apply them unless the user explicitly changes the project engine or asks for an external-engine task.
