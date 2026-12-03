# Blender 3.3 Compatibility Guide — Mandatory

## Scope and confidence

The project target is **Blender 3.3**.

The supplied `blender-skills` package explicitly requires **Blender 5.2 LTS or newer** and says it was verified on 5.3. Its `blender-core` skill, references, and scripts are written for that baseline. They are valuable as workflows and technical-art knowledge, but **their code must not be run directly in Blender 3.3**.

The separate five-skill `blender-agent-skills` package does not declare a Blender minimum version in the supplied README. Treat its scripts and MCP bootstrap code as unverified until inspected and tested.

No Blender executable was available in the preparation environment. This guide is a static compatibility adaptation using the supplied source code and official Blender 3.3 API documentation. It is not a claim that every script has been ported or runtime-tested.

## Hard rules

1. Check `bpy.app.version_string` in the actual Blender process before writing or running code.
2. Read the selected skill's adapted `SKILL.md`, then its `UPSTREAM-SKILL-5.2+-ONLY.md` or `UPSTREAM-SKILL-ORIGINAL.md` for methodology.
3. Inspect every property, operator, node type, socket, enum, add-on and exporter option used by a script.
4. Never run an upstream Blender 5.2+/5.3 script directly on the user's 3.3 project.
5. Port to a separate `ported/blender-3.3/` copy. Do not edit the upstream source.
6. Prefer `hasattr`, RNA property inspection, enum introspection and a small non-destructive test scene.
7. Preserve the original `.blend`; create a backup before destructive operations.
8. If a feature is absent in 3.3, explain the limitation and offer an actual 3.3 workflow. Do not invent an API or claim a different feature is equivalent.
9. State whether validation was static, API probe, minimal scene test, or full project test.

## Confirmed API differences and 3.3 alternatives

| Upstream 5.x pattern / feature | Blender 3.3 status | 3.3 alternative / rule |
|---|---|---|
| `node_group.interface.new_socket(...)` | Not the 3.3 group-interface API | Use `node_group.inputs.new("NodeSocketFloat", "Scale")` and `node_group.outputs.new(...)`. Inspect the socket type and identifier. |
| Geometry Nodes modifier `modifier.properties.inputs.Socket_2.value` | 5.2+ API | In 3.3, group inputs are exposed through modifier ID properties (commonly `modifier["Input_2"]`). Inspect the actual modifier keys and socket identifiers; do not hardcode an assumed index. |
| Action slots, layers, strips, channelbags, `action_ensure_channelbag_for_slot`, `fcurves.ensure` | Not available in 3.3 | Use `Action.fcurves`, `ActionGroups`, `FCurve` and `keyframe_insert`. One action is assigned through `animation_data.action`; no slot/channelbag layer model. |
| `material.surface_render_method` | Not available in 3.3 | Use the 3.3 material transparency properties such as `blend_method`, `shadow_method` and `alpha_threshold`, after checking the render engine. |
| Principled BSDF 5.x socket names | Several names/semantics changed | Inspect `bsdf.inputs.keys()`. In 3.3 common names include `Emission`, `Clearcoat`, `Clearcoat Roughness`, and `Specular`; do not assume `Emission Color`, `Coat Weight`, `Coat Roughness` or `Specular IOR Level`. |
| `ShaderNodeMix` | Not present in the 3.3 shader-node type list | Use the appropriate older node (`ShaderNodeMixRGB`, `ShaderNodeMixShader`, Math or Vector Math) based on the data being mixed. Do not substitute blindly. |
| `scene.compositing_node_group` / 5.0 compositor group API | Not the 3.3 compositor model | Use `scene.use_nodes = True` and `scene.node_tree` with the 3.3 compositor nodes. |
| `ImageFormatSettings.media_type` | Not available in 3.3 | Set `scene.render.image_settings.file_format` and the relevant FFmpeg settings; do not set `media_type`. |
| `BLENDER_EEVEE_NEXT` | Not available in 3.3 | Use `BLENDER_EEVEE` or `CYCLES`, based on the actual available render-engine enum. |
| AgX / Khronos PBR Neutral view transforms | Not available in 3.3 | Use an available transform such as `Filmic` or `Standard`; there is no exact one-click equivalent to AgX. |
| Blender extension `blender_manifest.toml` | Extension format is newer than 3.3 | Use the legacy add-on format with `bl_info`, `register()` and `unregister()`. |
| New Geometry Nodes Simulation/Repeat/For-Each zones, bundles/closures and SDF grids | Not available as the 5.x systems in 3.3 | Use only node types and fields present in 3.3; consider classic physics/particles or a baked/static procedural result where appropriate. |
| 5.2+ node-based Hair/Cloth Dynamics | Not available in 3.3 | Use classic particle hair, supported curves workflows, classic cloth simulation, or static/game-ready geometry. |
| `mesh.corner_normals` | Do not assume it exists in 3.3 | Use the 3.3 mesh loop/split-normal API (`calc_normals_split`, loop normals) where appropriate. |
| Auto Smooth in 3.3 | Available | `Mesh.use_auto_smooth`, `auto_smooth_angle`, sharp edges and Weighted Normal workflows are available; do not use newer Shade Auto Smooth/geometry-node replacements as if they were 3.3. |
| `gpu.init()` in the upstream core helper | 5.2+ guidance | Do not call it unless the 3.3 runtime actually exposes it. The `gpu` module exists; inspect its API. |
| `bpy.context.temp_override(...)` | Available from Blender 3.2 | Supported in 3.3; still check operator context and result. |
| `Mesh.attributes` / `Mesh.color_attributes` | Available in 3.3 | Can be used, but inspect attribute domain/type and color-space semantics. |
| Hair Curves data | Some Hair Curves API is present in 3.3 | `bpy.data.hair_curves` and curves sculpt operators exist; do not confuse this with the newer 5.2 node-based Hair Dynamics system. |
| `ShaderNodeBsdfHairPrincipled`, `ShaderNodeSeparateColor`, `ShaderNodeCombineColor` | Present in the 3.3 API | These nodes are not automatically incompatible; still inspect their sockets and supported render engine. |

## Per-skill compatibility status

All scripts from the Blender 5.2+/5.3 pack are **UNVERIFIED on Blender 3.3**. The risk below describes how much version-specific porting is likely, not a successful test result.

| Skill | 3.3 adaptation status | Main concern |
|---|---|---|
| `blender-core` | High — replace upstream execution/API assumptions | Explicit 5.2+ baseline, 5.x API guide, helper scripts |
| `blender-scene-setup` | Medium — workflow portable, scripts inspect | Asset library and RNA properties may differ |
| `blender-hardsurface-modeling` | Medium — modeling concepts portable | Auto Smooth/shading API and helper scripts |
| `blender-sculpting` | Medium — sculpt workflow portable | 5.x brush types and operator parameters |
| `blender-retopology-uv` | Medium/High — port and test | Operator properties and UV/retopo APIs |
| `blender-pbr-materials` | High — port required | Principled sockets, group interface, transparency API |
| `blender-texturing` | High — port required | Geometry Nodes interface, shader mix nodes, transparency |
| `blender-texture-baking` | Medium/High — port and test | Bake settings, node setup and color management |
| `blender-geometry-nodes` | High — use only the 3.3 node subset | New interface API and 5.x node/zone features |
| `blender-character-rigging` | Medium/High — test Rigify and scripts | Rigify version, action API and weight-paint defaults |
| `blender-facial-shapekeys` | Medium — workflow portable, script inspect | Shape-key operations and export options |
| `blender-animation` | High — port required | Actions/slots/layers/channelbags |
| `blender-clothing` | Medium/High — port and test | Material transparency and scripted modifiers/weights |
| `blender-hair-grooming` | High — replace newer features | Hair Dynamics, Geometry Nodes and material API |
| `blender-game-optimization` | Medium — inspect each script | Decimate/LOD settings and mesh API |
| `blender-export-pipelines` | Medium/High — test exporter versions | FBX/glTF add-on operator properties and export presets |
| `blender-rendering` | High — port required | AgX, EEVEE Next, compositor and `media_type` |
| `blender-lighting-lookdev` | Medium/High — port scripts | AgX and Action slots |
| `blender-stylized-npr` | High — port required | Node-group API, transparency, Grease Pencil version |
| `blender-environment-kits` | High — rebuild newer node graphs | Geometry Nodes interface/nodes and mesh normals |
| `blender-video-editing` | High — port required | VSE/compositor and `media_type` changes |
| `blender-simulation` | High — use classic 3.3 systems | 5.2 node-based Hair/Cloth Dynamics and GN simulation |
| `blender-time-of-day` | High — port required | AgX, 5.0 sky scattering option and GN interface |
| `blender-weather-fx` | High — port required | GN interface/nodes and AgX |
| `blender-addon-development` | High — use legacy add-on packaging | `blender_manifest.toml` and 5.0+ property rules |
| `blender-pipeline-automation` | Medium/High — inspect runner and helpers | Upstream core helper assumes 5.2+ |
| `blender-asset-qa` | Medium/High — port QA scripts | Color transforms and output/image API |
| `blender-workflow-recipes` | High — recipes must be re-evaluated | Chains together 5.3-specific skills/scripts |

### Five additional Blender agent skills

| Skill | How to use in this project |
|---|---|
| `concept-target-visual-gate` | Methodology is broadly portable; use for visual comparison and honest review gates. |
| `blender-staged-scene-construction` | Useful for large procedural scenes; inspect and port scripts, CLI and GLB export steps before use. |
| `blender-mcp-isolated-sessions` | Conditional only. Requires the exact MCP add-on internals and permission to start a separate Blender process/port. Never launch automatically. |
| `voxel-diorama-blender` | Conditional only for voxel/isometric art. Its AgX setup and scripts must be adapted to 3.3. |
| `blender-rig-verification` | Specialized for analytic mechanical rigs and web render-sequence delivery; not the default character-rigging workflow. Inspect all code before use. |

## Safe API probe

Use `tools/blender_33_api_probe.py` in the actual Blender 3.3 process. It only reads version/API availability and does not modify the scene.

A successful probe does not prove a full script works. It only confirms that the queried API symbols exist.

## Official Blender 3.3 references

- Blender 3.3 Python API — Action: https://docs.blender.org/api/3.3/bpy.types.Action.html
- Blender 3.3 Python API — NodeTree: https://docs.blender.org/api/3.3/bpy.types.NodeTree.html
- Blender 3.3 Python API — NodeTreeInputs: https://docs.blender.org/api/3.3/bpy.types.NodeTreeInputs.html
- Blender 3.3 Python API — Mesh: https://docs.blender.org/api/3.3/bpy.types.Mesh.html
- Blender 3.3 Python API — Material: https://docs.blender.org/api/3.3/bpy.types.Material.html
- Blender 3.3 Python API — ImageFormatSettings: https://docs.blender.org/api/3.3/bpy.types.ImageFormatSettings.html
- Blender 3.3 Python API — Scene: https://docs.blender.org/api/3.3/bpy.types.Scene.html
- Blender 3.3 Python API — ShaderNodeBsdfPrincipled: https://docs.blender.org/api/3.3/bpy.types.ShaderNodeBsdfPrincipled.html
- Blender 3.3 API change log: https://docs.blender.org/api/3.3/change_log.html
- Blender 3.3 Manual — Principled BSDF: https://docs.blender.org/manual/en/3.3/render/shader_nodes/shader/principled.html
- Blender 4.0 Release Notes — AgX was added in Blender 4.0: https://developer.blender.org/docs/release_notes/4.0/color_management/
- Blender 4.2 Release Notes — Khronos PBR Neutral was added in Blender 4.2: https://developer.blender.org/docs/release_notes/4.2/rendering/
- Blender 3.3 Python API — shader node type list: https://docs.blender.org/api/3.3/bpy.types.ShaderNode.html
- Blender 3.3 Python API — Curves operators: https://docs.blender.org/api/3.3/bpy.ops.curves.html
