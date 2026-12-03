# BLENDER-SKILLS-REFERENCE.md

Important: the 28-skill upstream Blender pack requires Blender 5.2 LTS+ and was verified on 5.3. This bundle is for methodology/reference only. Read `BLENDER-3.3-COMPATIBILITY.md` before any Blender implementation. No script is approved for direct use on Blender 3.3.

## Section A — Blender specialist skills (28)


# blender-addon-development

> Source file: `sources/blender/blender-skills/skills/blender-addon-development/SKILL.md`


---
name: blender-addon-development
description: Write Blender 5.3 add-ons as extensions - blender_manifest.toml, operators/panels/menus/property groups/preferences, bpy.props rules after 5.0, undo/redo, modal and timer patterns, gpu drawing (no bgl), bundling Python wheels, CLI validate/build/install, testing headless, extensions platform publishing. Use when creating or fixing a Blender add-on, tool, or UI.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Add-on (Extension) Development

The execution model is in `blender-core`. Start from `assets/addon_template/` (validated, built, and registered in CI): `blender_manifest.toml`, `__init__.py`, `operators.py`, `ui.py`.

## Procedure
1. Copy the template, then set `id` (lowercase_underscores, permanent), `name`, `tagline` (no trailing period, ≤ 64 chars), `maintainer`, `version` (semver), `license` (SPDX, GPL-3.0-or-later for code using bpy), and `blender_version_min = "4.2.0"` or higher if you use newer APIs (e.g. `"5.2.0"` for the GN `properties.inputs` API).
2. Write classes with the prefix convention `MYTOOL_OT_x` (operator), `_PT_` (panel), `_MT_` (menu), `_PG_` (property group), `_AP_` (preferences), `_UL_` (UI list). `bl_idname` for operators is `my_tool.verb_noun`.
3. Validate and build:
   ```
   blender --command extension validate ./my_tool
   blender --command extension build --source-dir ./my_tool --output-dir ./dist
   blender --command extension install-file -r user_default -e ./dist/my_tool-1.0.0.zip
   ```
4. Test headless: register the package in-process, call operators with `temp_override`, and assert on data (see `tests/test_addon.py` in this repo).

## Rules (extension-era, 5.x)
- **Relative imports only** (`from . import ops`). The package name is decided by Blender, so preferences use `bl_idname = __package__`.
- No `bl_info` (it's ignored for extensions). Everything goes in the manifest.
- **No network or file access at import/register time.** Declare `[permissions]` (`files`, `network`, `clipboard`, `camera`, `microphone`) with a reason. Check `bpy.app.online_access` before any network call.
- **Third-party Python packages**: ship `.whl` files in `./wheels/` and list them under `wheels = [...]`. Never `pip install` at runtime. Platform-specific wheels require `platforms = [...]`.
- **Properties (5.0+)**: `bpy.props` values are attributes, not dict entries (`scene["my_prop"]` no longer reaches them). For read-only props use `options={'READ_ONLY'}`. `get_transform`/`set_transform` adapt values while keeping storage. Register with `PointerProperty(type=PG)` on an ID type, and `del` it on unregister.
- **Operators**: `bl_options={"REGISTER","UNDO"}` for undo plus a redo panel. `poll()` guards the context. Return `{"FINISHED"}`/`{"CANCELLED"}`. `self.report({"WARNING"}, msg)` for user feedback. Don't call other operators in loops if a data API exists.
- **UI**: `layout.use_property_split = True` gives modern alignment. Panels in the N-panel use `bl_region_type="UI"` + `bl_category`. Append menu entries with `VIEW3D_MT_*.append(func)` and remove them on unregister.
- **Unregister** everything in reverse order (classes, props, menus, handlers, timers, keymaps, draw handlers). Leaks break reloading.
- **Drawing** (overlays): `gpu` module + `gpu_extras.batch`. `bgl` was removed in 5.0. Textures come from `gpu.texture.from_image(img)`. For scene-linear images use `draw_texture_2d(..., is_scene_linear_with_rec709_srgb_target=True)`.
- **Long tasks**: a modal operator with a timer (`wm.event_timer_add`), or `bpy.app.timers.register` with chunked work. Never block the UI for seconds.
- **Handlers**: decorate persistent ones with `@bpy.app.handlers.persistent`. Keep them cheap (they run every frame/depsgraph update).
- **Keymaps**: add them to `wm.keyconfigs.addon`, store `(km, kmi)` pairs, and remove them on unregister.
- **Translations / i18n**: `bpy.app.translations.register(__package__, dict)`.

## Publishing (extensions.blender.org)
The Blender ID account uploads the built zip. Requirements: a valid manifest, a GPL-compatible license, no obfuscated code, no bundled binaries without source, and permissions declared. Screenshots/README go on the website listing. Update with a higher `version`.

## Gotchas
- `context.scene` inside a draw function can be `None` in some editors. Guard it.
- Storing Blender data references (`bpy.types.ID`) in Python globals crashes after undo or file load. Store names or `session_uid`, and look them up again.
- `bpy.utils.register_class` fails if annotations use `=` instead of `:` for properties.
- 5.0 made several bundled modules private (`rna_info`, `bl_ui_utils`...). Don't import them.
- 5.1 no longer loads the user site-packages by default. Bundle wheels instead of relying on user installs.
- 5.2: `PreferencesFilePaths.active_asset_library` indices are offset (the "All"/"Essentials" entries come first). `UILayout.template_palette(color=)` is removed. New: `UILayout.link`, `UILayout.textbox`, `bpy.data.all_ids`, `Window.screenshot`.
- 5.3: `bpy.data.all_ids` order is an implementation detail. New: `UILayout.label_multiline()`, `auto_keymap=` on `invoke_popup`/`popover`, `window_manager.undo_stack` (read-only), `constraints.new(type, name=)`, `KDTree(n, dimensions=2)`, `gpu.types.GPUStorageBuf`, and bundled `OpenEXR`/`opentimelineio` modules. Vulkan is the default GPU backend on Windows/Linux, so test `gpu` drawing there.




# blender-animation

> Source file: `sources/blender/blender-skills/skills/blender-animation/SKILL.md`


---
name: blender-animation
description: Animation in Blender 5.3 - slotted/layered actions and the channelbag API, Python keyframing, F-curves, game loops with pop/hitch checks, NLA clips, pose library, mocap/BVH/Mixamo retargeting with auto bone maps, baking control rigs to export skeletons, root motion, per-clip export. Use for any keyframe, action, NLA, mocap, or animation-export task.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Animation

The execution model is in `blender-core` (its `references/bpy-patterns.md` has verified keyframe/driver snippets). Rigs are in `blender-character-rigging`.

## 5.x data model (what changed)
- An **Action** holds **slots** (one per animated ID) and **layers → strips → channelbags → F-curves**. A single action can animate several objects (e.g. a rig and its camera) through different slots.
- Assign: `ob.animation_data.action = act`, then make sure `ob.animation_data.action_slot` is set (picked automatically when a suitable slot exists; otherwise `act.slots.new(id_type="OBJECT", name=ob.name)`).
- F-curves: `cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)`, then `cb.fcurves.ensure(path, index=i, group_name=...)`. `action.fcurves` **no longer exists**.
- The simplest route is still `pb.keyframe_insert("rotation_quaternion", frame=f)`, which creates the action, slot and channelbag.

## Workflow (keyframe animation, studio style)
1. **Blocking**: key poses on every channel (`CONSTANT` interpolation, `bpy.context.preferences.edit.keyframe_new_interpolation_type`) on golden frames (contact, down, passing, up for walks).
2. **Breakdowns**: add in-betweens that define arcs and spacing.
3. **Spline**: switch to `BEZIER`, fix spacing in the Graph Editor, and clean overshoot. Auto-clamped handles avoid overshoot.
4. **Polish**: offsets/overlap (follow-through on hair, tails, cloth bones), arcs, moving holds (never a perfectly frozen character), and contact stability (feet locked with IK).
5. **Review**: MCP `look(mode="frames", frame_count=8)` or a Workbench playblast (`blender-rendering`).

## Game animation rules
- **One action per clip**, named `<Rig>_<Clip>` or just `<Clip>`, with a fake user so it survives saving.
- **Loops**: first and last frames identical. Export frames 1..N and let the engine drop the duplicate, or exclude the last frame (UE/Unity "loop pose" options). An F-curve `CYCLES` modifier helps preview but **doesn't export**, so bake it. Verify with `scripts/loop_check.py -- --object RIG --action Walk [--root-motion root] [--fix]`: it reports pose **pops** (last ≠ first, per bone, in deg/m) and speed **hitches** across the seam, and `--fix` keys the first-frame values on the last frame (root travel is kept).
- **FPS**: author at 30 (or 24) and let engines resample. Set `scene.render.fps` before importing mocap.
- **Root motion**: the root bone carries the translation (and yaw). The hips keep the bob/sway. `scripts/bake_action.py --root-motion xy` moves the hips' ground motion to the root. In-place clips: the root stays at the origin.
- **Additive/overlay** clips (aim offsets, breathing) are exported as normal clips and marked additive in the engine.
- Keep the bone transform channels the engine expects. **Don't animate bone scale** unless the engine supports it (Roblox and many mobile pipelines don't).

## Bake control rig → export skeleton
```
scripts/bake_action.py -- --list
scripts/bake_action.py -- --source RIG_Body --target GAME_RIG_Body [--actions Walk Run] [--root-motion xy --hips spine]
```
This gives one baked action per clip (`GAME_RIG_Body|Walk`), cleaned, with fake users, plus one muted NLA track per clip (`CLIP_Walk`) so FBX (`bake_anim_use_nla_strips`/all actions) and glTF (`ACTIONS` mode) export every clip. The target's constraints are muted afterward so it plays the baked data; run `--follow` to drive it live again. Self-bake (IK/constraints → keys on the same rig): `--source X --target X`.

## Mocap and retargeting
- Import: `bpy.ops.import_anim.bvh(filepath=..., global_scale=0.01 if cm else 1, rotate_mode="NATIVE", update_scene_fps=True)`, `import_scene.fbx` (Mixamo, `automatic_bone_orientation=True`).
- Retarget: `scripts/retarget.py -- --source Mocap --target GAME_RIG [--map auto|map.json] [--in-place] [--name Walk]`. Each target bone gets the source bone's **world rotation change from rest** on its own rest orientation, so rolls, bone axes, Y-up/cm FBX object transforms and proportions don't matter. The hips travel is scaled by the hips-height ratio. Keys go straight into a new `TARGET|Name` action (quaternion, linear, fake user). Measured on a Mixamo-style rig (Y-up, 0.01 scale, rolled) → Rigify-named rig with 15% longer legs: 17 bones, < 0.1° error.
- The auto map understands Mixamo (`mixamorig:LeftUpLeg`), Rigify `DEF-`/`ORG-`, UE/Unity/BVH-style names, and spine chains of different lengths. Check it first with `--show-map` (`unmapped_key_parts` must be empty), and pass a JSON `{target: source}` for anything custom (fingers, props).
- **Rest poses must match** (T vs A matters most): pose the target's rest like the source's first. Then clean, add root motion, and export with `bake_action.py`.
- Clean mocap: decimate keys (`graph.decimate`, ratio 0.3–0.5), use an F-curve `SMOOTH` modifier or the Butterworth filter (`graph.butterworth_smooth`), and fix foot sliding with IK pins and then bake.
- Production retarget tools: Auto-Rig Pro (paid), Rokoko (free), and the engine-side retargeters (UE IK Retargeter, Unity Humanoid).

## NLA and pose library
- NLA: push actions down as strips (`track.strips.new(name, start, action)`) to layer/blend clips (blend type `REPLACE`/`ADD`/`COMBINE`), and use Tweak mode to edit. Strips need an action slot set when the action has several slots (`strip.action_slot`).
- The pose library (bundled `pose_library`) stores poses as **assets**: `poselib.create_pose_asset(pose_name=...)`, `poselib.apply_pose_asset` / `blend_pose_asset`. Use it for hand shapes, face poses, and a T/A rest pose.

## Shape keys and other properties
Any property can be keyed: `kb.keyframe_insert("value", frame=f)` (shape key), `mat.node_tree.nodes[...].inputs[...].keyframe_insert("default_value")` (materials, which engines usually ignore), custom props `ob.keyframe_insert('["prop"]')`.

## Gotchas
- `pb.matrix = ...` followed by `keyframe_insert` needs the right `scene.frame_set(f)` **first**, or an evaluation overwrites the pose.
- Connected bones (`use_connect`) can't translate. Hips/pelvis must be unconnected from the root.
- `bake_action` with visual keying reads **evaluated** poses, so constraints, IK and drivers are all captured. Mute the target's own constraints afterward (the script does), or they keep overriding the keys.
- Quaternion vs Euler: game bones should use `QUATERNION` (no gimbal lock, smooth slerp). Euler is fine for single-axis controls. Don't mix modes between keys. 5.3 converts existing animation: `pose_bone.convert_rotation_mode("QUATERNION", bake=False)` (also on objects) or `anim.rotation_mode_convert(mode=...)` for the selection.
- glTF sampling: `export_force_sampling` bakes every frame (the safe default). Non-linear F-curve modifiers and drivers only export when sampled.




# blender-asset-qa

> Source file: `sources/blender/blender-skills/skills/blender-asset-qa/SKILL.md`


---
name: blender-asset-qa
description: Mandatory review gate for any mesh or asset created or edited in Blender. Detects z-fighting, floating/detached parts, inverted or inconsistent normals, non-manifold/open geometry, degenerate faces, duplicate verts, n-gons, unapplied scale, UV problems, bad skin weights, material/texture errors, and renders multi-angle review sheets. Use before calling any modeling, export or delivery task done.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Asset QA (review gate)

Never assume a generated or edited mesh is correct. Check it with numbers, then look at it.

## Procedure
1. **Automated check**, passing one asset's objects together:
   `scripts/qa_check.py -- --objects Body Head Hat --profile game`
   Profiles: `game` (default), `render` (lenient), `print` (watertight required), `roblox` (20k tris/mesh, watertight, no n-gons, ≤4 influences).
2. **Fix every `errors` entry** (table below), then re-run until `"pass": true`. Each warning must be either fixed or explicitly accepted, with the reason reported to the user.
3. **Visual check, always**:
   - Live: MCP `look` with `mode="angles"` on the targets, once in `material`/`solid` shading and once in `wireframe`. Use `xray` for internals.
   - Headless: `scripts/review_shots.py -- --objects ... --mode random` (one color per object, which makes detached pieces obvious), then `--mode wire` for topology. Open the returned PNG.
4. Report: tris per object, issues fixed, and remaining accepted warnings.

## What each finding means → fix
| Finding | Cause | Fix |
|---|---|---|
| `zfighting` A<->B | two surfaces facing the same way within `--eps` (1 mm) that overlap | delete the hidden duplicate, or offset ≥ 2–5 mm along the normal, or boolean/merge them |
| `back_to_back` | faces touching with opposite normals (boxes glued face-to-face) | delete the hidden faces (wasted tris, bake artifacts) |
| `floating` | island/object not touching any other part within `--tol` | move it to make contact (snap), bridge it, or join and merge. If floating is intended (sparks, UI), check it separately |
| `enclosed` | part fully inside another, not touching (eyes, internal mechanics) | usually fine. Confirm it's intended |
| `inside_out_islands` | closed part with normals pointing in | `mesh.normals_make_consistent(inside=False)` on that part |
| `inconsistent_normals_edges` | neighbouring faces wound in opposite directions | recalc normals; if it persists, look for non-manifold seams |
| `nonmanifold_edges` / `wire_edges` | >2 faces per edge, or stray edges | dissolve/delete the extra faces; `delete_loose` |
| `boundary_edges` | open holes (bad for print/Roblox/bakes) | fill (`fill_holes`/`edge_face_add`) or cap |
| `degenerate_faces` / `zero_length_edges` | collapsed geometry | `dissolve_degenerate(threshold=1e-4)` |
| `duplicate_verts` | unwelded seams | `remove_doubles(threshold=1e-4)` (Merge by Distance); check UV seams after |
| `ngons` | faces with >4 sides | triangulate/quadrangulate locally; n-gons are fine only on flat hard-surface faces that never deform |
| unapplied/negative scale | object transform | `transform_apply(rotation=True, scale=True)`; negative scale flips normals on export |
| `uv_maps: 0` / zero-area UV / overlap | missing or bad unwrap | `blender-retopology-uv` |
| unweighted / >4 influences | skinning | `blender-character-rigging` (`rig_check.py`) |
| `ground_z` ≠ 0 | asset floats or sinks | move the origin to the bottom and set z = 0 (props) |
| faces on empty/missing slot | material removed or index out of range | assign a material; engines show grey/magenta |
| `feeds [...] but is sRGB` | normal/roughness/metal/AO map tagged as color | `image.colorspace_settings.is_data = True` (Non-Color) |
| missing texture file | broken path, unpacked | relink (`blender-scene-setup` path cleanup) or pack |
| unused slot / Non-Color base color | leftovers, wrong tag | remove the slot; base color and emission are sRGB |

## Manual checks the script can't fully judge
- **Silhouette and proportions** at the target camera distance. Compare with references and real-world size (`ob.dimensions`).
- **Shading artifacts**: smoothing on hard edges (needs sharp edges/weighted normals), and pinching at poles on curved surfaces.
- **Intersections that look wrong** (a leg clipping a seat), even though they're "attached".
- **Interior/hidden geometry** that wastes tris (use `xray`).
- **Deformation**: pose the rig at extremes (elbow 140°, knee 150°, shoulder raised) and look for collapsing volume.
- **Material assignment**: slots and color spaces are checked automatically. Still look at whether each part got the *intended* material.

## Tuning
- `--eps` is the z-fight distance. Raise it to 0.005 for large environment scenes, and lower it to 0.0002 for tiny jewelry.
- `--tol` is the contact tolerance for detached parts. Raise it for chunky kitbash.
- `--no-modifiers` checks the base mesh. By default the evaluated (modifier) result is checked, which is what gets exported.
- Above `--max-tris` (300k), the z-fight and floating checks are skipped. Check high-poly sources per part instead.




# blender-character-rigging

> Source file: `sources/blender/blender-skills/skills/blender-character-rigging/SKILL.md`


---
name: blender-character-rigging
description: Character rigging in Blender 5.3 - Rigify metarig fit/generate, bone naming/roll/collections, DEF/MCH/control layers, IK/FK, robust skinning (heat + proxy fallback), weight-painting rules, correctives, engine game skeletons (Unity, Unreal, Roblox R15), rig validation and deformation stress tests. Use for armature, skinning or weights tasks.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Character Rigging

The execution model is in `blender-core`. Faces and shape keys are in `blender-facial-shapekeys`, animation in `blender-animation`.

## Pipeline (scripts chain; each returns JSON)
1. **Prepare the mesh**: scale applied, facing **-Y**, feet at Z=0, centered on X=0, symmetric, in T- or A-pose (A-pose 30–45° deforms shoulders better). Run `blender-asset-qa` first.
2. **Metarig**: `scripts/rigify_build.py -- --add basic_human --fit Body` (`human` adds a full face rig; for games use `--no-face` + shape keys).
3. **Place the joints** (the fit only scales). Edit bones in X-ray against the mesh: joints sit at the **pivot of rotation** (inside the volume, not on the surface). The elbow and knee need a slight bend toward their natural direction (elbow back, knee forward) so the IK solves the right way. Symmetrize: `bpy.ops.armature.symmetrize()`. Check with `look` (`shading="xray"`).
4. **Generate**: `--metarig META_Body --generate` gives `RIG_Body` (control rig: FK/IK, IK/FK snapping, tweak bones, bone collections).
5. **Skin**: `scripts/bind_mesh.py -- --armature RIG_Body --meshes Body`. It uses heat weights, switches to the voxel-proxy transfer automatically when heat fails (non-manifold, kitbashed or AI meshes), then cleans to 4 influences and normalizes.
6. **Stress test**: `scripts/stress_poses.py -- --armature RIG_Body`, then `look(mode="frames", frames=[1,10,20,30,40,50])`. Fix collapsing elbows, candy-wrapped forearms, a sunken shoulder or a hip crease (below).
7. **Engine skeleton**: `rigify_build.py -- --rig RIG_Body --game-skeleton` gives `GAME_RIG_Body` = `root` + DEF bones in a clean hierarchy, with `DEF-` stripped, constrained to the control rig and with the meshes re-targeted. Animate with the control rig, then bake to the game skeleton and export it (`blender-animation` → `blender-export-pipelines`).
8. **Validate**: `scripts/rig_check.py -- --armature GAME_RIG_Body --profile unity|unreal|roblox [--fix]`.

## Bone rules
- **Layers of a production rig**: `DEF` (deforming, the only ones exported), `ORG` (original metarig copy), `MCH` (mechanism helpers), controls (what animators touch). Never weight to control/MCH bones.
- **Naming**: `.L`/`.R` suffixes (mirror tools, Rigify and `rig_check` depend on them). Unique, ASCII. Bone collections (`arm.collections.new("FK")`, `bcoll.assign(bone)`) replace the old bone layers.
- **Roll**: consistent local axes. Y points down the bone; recalc with `armature.calculate_roll(type="GLOBAL_POS_Z")` for limbs, or per chain. Mirrored bones must have mirrored roll (`rig_check` flags this).
- **Chains**: connected parent→child for limbs. Spine 3–5 bones, neck 1–2. Twist bones on the forearm and upper arm (Rigify's `.001` segments) prevent candy-wrapping.
- The root bone sits at the origin, Y-forward, carries no weights, and is used for root motion.
- **Scale**: armature object scale 1, rotation 0. Apply before skinning. Non-uniform bone scale animation breaks engines.

## Weight painting rules (what pros check)
- ≤ 4 influences per vertex (mobile/Roblox), ≤ 8 on PC if the engine supports it. Always normalized. Weights below 0.01 removed.
- **Smooth falloff across joints**: a 50/50 blend at the joint line, fading over ~1–2 edge loops. A hard 1/0 cut shows a crease; too wide gives rubbery limbs.
- **Elbows/knees**: weight the outer side to the upper bone longer so the joint keeps volume. Add a helper/corrective bone or corrective shape for sharp bends.
- **Shoulders**: blend the clavicle, upper arm and spine. Test arms raised above the head (stress frame 10).
- **Hips**: the thigh-pelvis blend in front stays tight (crease) and soft at the back (glutes).
- **Head/neck**: rigid head (100% head bone above the jawline), smooth neck blend. Props (helmets, armor plates) get 100% weight to a single bone, so they stay rigid with no stretching.
- **Mirror**: paint one side, then `object.vertex_group_mirror(all_groups=True, flip_group_names=True, use_topology=False)`, or work with X-mirror on.
- **Tools** (live): Weight Paint mode with auto-normalize on (5.3 default, with Multi-Paint and Mirror Vertex Groups; brushes `Add Weight`/`Set Weight`, plus automasking), the gradient tool, Smooth (`vertex_group_smooth`), Levels, and `object.data_transfer` from a good mesh (clothing gets its weights from the body).

## Correctives (beyond weights)
Corrective shape keys driven by bone rotation fix elbows, knees and shoulders in hero rigs. Sculpt the fix in the posed state (`modifier_apply_as_shapekey` or the Corrective Shape Keys add-on approach), then drive the key value from the bone's local rotation (driver `TRANSFORMS` var `ROT_X` in `LOCAL_SPACE`, mapped from 0 at rest to 1 at full bend). Games: correctives export as blendshapes. Drive them in the engine (UE Pose Driver / Unity script) or bake them into the animation.

## Engine skeleton specifics
- **Unity Humanoid**: Hips → Spine → Chest → Neck → Head, plus limbs. The game skeleton maps automatically (`rig_check --profile unity` shows the mapping). T-pose bind pose recommended.
- **Unreal**: retarget to the UE5 Mannequin with IK Retargeter. Matching names (`pelvis`, `spine_01`, `thigh_l`...) speeds up chain mapping (`--profile unreal` lists the gaps). No leaf bones.
- **Roblox R15**: a fixed hierarchy and names (`LowerTorso`, `UpperTorso`, `LeftUpperArm`...), `Root > HumanoidRootNode > LowerTorso`, no weights on Root, ≤ 4 influences. Build it manually or from Roblox's Blender template rather than Rigify. Details are in `blender-export-pipelines/references/roblox.md`.

## Gotchas
- `rigify_generate` needs the metarig **selected and active** (`temp_override` isn't enough). The scripts handle this.
- "Bone Heat Weighting: failed to find solution" comes from non-manifold, intersecting parts or tiny scale. `bind_mesh.py` falls back to proxy. Fix the scale first.
- Meshes parented with "Keep Transform" but with unapplied scale get a double transform. Apply the scale before parenting.
- Modifier order: Armature should come **after** shape-key-like deforms and **before** Subdivision/Corrective Smooth (Corrective Smooth after Armature reduces collapsing).
- 5.0: `bone.select` is gone. Use `pose_bone.select` or `edit_bone.select`. `bone.hide` affects edit bones too.




# blender-clothing

> Source file: `sources/blender/blender-skills/skills/blender-clothing/SKILL.md`


---
name: blender-clothing
description: Game clothing in Blender 5.3 - garments from body regions (ease offset, thickness), skin-weight transfer, hiding covered body faces, cloth-sim draping for folds, body-morph shape keys on garments, layered clothing, pose-aware poke-through checks, sim-to-game-mesh cleanup. Use for shirts, pants, armor, outfits, layered or swappable clothing.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Clothing

The execution model is in `blender-core`. The rig and weights are in `blender-character-rigging`, classic cloth settings in `blender-simulation`, and Roblox layered clothing cages in `blender-export-pipelines` (references/roblox.md).

## One call each
```
scripts/garment.py -- --body Body --group Torso --name Shirt --hide-body
scripts/garment.py -- --body Body --zmin 0.45 --zmax 1.05 --name Pants --offset 0.01 --drape 40 --morphs
scripts/garment.py -- --body Body --group Torso --name Armor --offset 0.02 --thickness 0.008
scripts/garment.py -- --check Shirt --body Body          # pose the rig first: checks the current pose
```

## How pros build game clothing
1. **Shape**: start from the body (extract + offset) for fitted clothes, or from flat patterns sewn by cloth sim (Marvelous Designer or Blender cloth with sewing springs) for loose ones. Simulate on the body in its **rest pose** (A/T).
2. **Game mesh**: retopo the high/sim result to clean, even quads with loops at the joints (elbows, knees, shoulders get 3 loops), then UV it. Bake folds into normal maps (`blender-texture-baking`) so the low mesh stays light.
3. **Skin**: copy weights from the body (same bones, same influences), clean them (limit 4, normalize, drop < 0.001), then blend toward smoother weights only on loose parts (skirts, coats) and add extra bones for those.
4. **Hide what's covered**: delete body faces under the garment (save tris, stop poke-through) or mask them per outfit. Keep one ring of skin under cuffs and collars.
5. **Verify in motion**: stress poses (`blender-character-rigging` `stress_poses.py`), then `--check` in each. Fix by easing (offset), smoothing the body there, weight tweaks, or hiding.

## garment.py
- Region: `--group` (body vertex group, weight > 0.5) or a world `--zmin/--zmax` band. The faces are copied in world space and pushed out along the vertex normals by `--offset` (ease: 5–10 mm fitted cotton, 10–20 mm jackets, 15–30 mm armor). Then `Solidify` adds `--thickness` (2–4 mm fabric, 5–10 mm leather/armor), growing outward. UVs carry over from the body.
- Weights: Data Transfer (`POLYINTERP_NEAREST`, all groups by name), applied, limited to `--max-influences`, normalized and cleaned. The body's Armature modifier is added and parented to the rig.
- `--hide-body`: `Hidden_<name>` vertex group (the region shrunk by one ring) + an inverted Mask modifier on the body. Swappable outfits toggle masks. For export, delete those faces on a body copy instead.
- `--drape N`: classic cloth (cotton-ish: mass 0.15, tension 15, bending 0.5, quality 8). The top 8% is pinned, the body collides at 3 mm, it settles N frames, then the result is applied. That gives gravity folds on loose areas. Use 30–60 frames.
- `--morphs`: for each body shape key, a same-named garment shape key, via Surface Deform bound in the rest pose and applied as a shape key per morph. Engines drive body and garment keys together (fat/thin, muscle, breathing). Measured: a 30% body morph pokes through 346 verts. With the matching garment key, 0.
- **Poke check** (also run at the end of every build): casts along each body vertex normal. If the garment is hit inward before outward (or sits < 0.5 mm away), it's poke-through. Verts that hit no garment within 0.1 m aren't covered and are ignored. It reports `covered_verts`, `poke_verts` and `poke_max_m`, uses the **evaluated** pose, and respects the body masks.

## Layered clothing
- Order from the skin out: underwear/base → shirt → vest → jacket → armor. Each layer offsets from the one below (run `garment.py --body Shirt` for a vest over the shirt) and copies weights from the body, not from the layer below.
- Interpenetration between layers in motion usually comes from mismatched weights. Copying all layers from the same body keeps them moving together.
- Roblox layered clothing needs `<Name>_InnerCage` + `<Name>_OuterCage` built from Roblox's template cages (same vert order/UVs). Other engines (UE Mutable/Unity) blend shape keys or use body-hiding masks. Same principle.

## Gotchas
- `shape_key_add()` creates keys at value 1.0 (measured). Set `.value = 0` when authoring morphs from Python.
- Surface Deform for **morphs only**: if left live together with an Armature modifier, the pose is applied twice. `--morphs` removes it after baking the keys.
- Apply the body's scale before building. Offsets and thickness are in meters.
- Cloth sims need the body's collision mesh at a modest resolution. Decimate a proxy for the collision if the body is > 50k verts.
- Run `blender-asset-qa` on the final garment (z-fighting with the body, floating parts, normals) and check its tris against `blender-game-optimization` budgets.




# blender-core

> Source file: `sources/blender/blender-skills/skills/blender-core/SKILL.md`


---
name: blender-core
description: Foundation for any Blender 5.2+ task an agent drives - running bpy via MCP (live) or headless CLI, context overrides, locale-safe node lookup, enum discovery, 5.x API changes, verification. Use first for any Blender, bpy, .blend or 3D-asset request; routes to the specialized blender-* skills.
license: MIT
compatibility: Blender 5.2 LTS or newer, verified on 5.3. Optional blender-mcp server for live sessions.
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Blender Core (5.2 LTS+, 5.3)

## Route to the specialized skill
| Task | Skill |
|---|---|
| Units, collections, naming, linking, asset libraries | `blender-scene-setup` |
| Hard-surface modeling, bevels, booleans, normals | `blender-hardsurface-modeling` |
| Sculpting, multires, remesh | `blender-sculpting` |
| Retopology, UV unwrap, texel density | `blender-retopology-uv` |
| PBR materials, color spaces, texture sets | `blender-pbr-materials` |
| Wear, grime, dust, decals, trim sheets, texture painting | `blender-texturing` |
| Baking high→low maps (normal, AO, curvature, ...) | `blender-texture-baking` |
| Geometry Nodes, procedural modeling | `blender-geometry-nodes` |
| Body rigging, Rigify, weight painting | `blender-character-rigging` |
| Face rig, shape keys, ARKit, visemes | `blender-facial-shapekeys` |
| Keyframes, actions, NLA, mocap retarget, loops, root motion | `blender-animation` |
| Garments, layered clothing, body poke-through | `blender-clothing` |
| Hair, fur, grooming, hair cards | `blender-hair-grooming` |
| Poly budgets, LODs, draw calls, cleanup | `blender-game-optimization` |
| Export: glTF/FBX/USD to Roblox, Unity, Unreal, Godot, web | `blender-export-pipelines` |
| Cycles/EEVEE settings, compositor, batch render | `blender-rendering` |
| Lighting, HDRI, camera, turntable | `blender-lighting-lookdev` |
| Toon/cel/anime shading, outlines, Line Art, Grease Pencil | `blender-stylized-npr` |
| Terrain, biome scatter, modular kits | `blender-environment-kits` |
| Video editing (VSE), motion tracking, camera solve | `blender-video-editing` |
| Time of day, night, sunset, fog, mood (cyberpunk, horror...) | `blender-time-of-day` |
| Rain, snow, wet surfaces, puddles, lightning, dust/embers | `blender-weather-fx` |
| Cloth, rigid body, fluids, hair, GN physics | `blender-simulation` |
| Writing add-ons / extensions | `blender-addon-development` |
| Batch/headless pipelines, file conversion | `blender-pipeline-automation` |
| Checking a mesh/asset before delivery (always) | `blender-asset-qa` |
| End-to-end playbooks (prop, character, Roblox, product shot) | `blender-workflow-recipes` |

## Execute
**Live (blender-mcp `execute_blender_code`)**: work in small steps and print only what you need. To call a skill script, import it:
```python
import sys, importlib; sys.path.insert(0, r"<skills_dir>/blender-asset-qa/scripts")
import qa_check; importlib.reload(qa_check); print(qa_check.run(objects=["Chair"]))
```
Each MCP call runs in a **fresh namespace**: re-`import` in every call. That's cheap because modules stay cached in `sys.modules`. `reload` only after editing a script.
**Headless (any agent with a shell)**: this prints only the script's JSON (`@@JSON@@` lines):
```
python <skills_dir>/blender-core/scripts/run_in_blender.py --blend in.blend <script.py> -- --objects Chair --save out.blend
python <skills_dir>/blender-core/scripts/run_in_blender.py --expr "import bpy; print(len(bpy.data.objects))"
```
**Windows + Git Bash**: call `run_in_blender.py` normally, with no `MSYS_NO_PATHCONV=1` prefix and no `cygpath`: it undoes Git Bash's path rewriting itself (`//out.png` → `/out.png`), so `~/.claude/skills/...` paths and `//` blend-relative paths both work. Calling `blender` directly from Git Bash is not covered: write `//out.png` as `//./out.png` there, or go through `run_in_blender.py`.
Raw form: `blender -b in.blend --factory-startup --python-exit-code 1 -P x.py -- args`. Every script here exposes `run(**kw) -> dict` and the same flags after `--`.
**First call in a session**: `scripts/env_report.py`, which returns the version, engines, GPU, add-ons, units, color management and scene counts.

## Rules
- **Data API over operators**: use `bpy.data`, `bmesh`, `mesh.attributes`, and `foreach_get/set` with numpy. Operators depend on context and selection, and many need a 3D View, which background mode doesn't have.
- If an operator is unavoidable: `with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]): bpy.ops...`. Check that the result is `{'FINISHED'}`.
- **Edit mode isolation**: `ob.data` isn't updated while in Edit Mode. Use `bmesh.from_edit_mesh` + `bmesh.update_edit_mesh`, or switch to OBJECT mode before reading.
- **Nodes**: find them by `type` (`n.type == "BSDF_PRINCIPLED"`), never by `name`, because names are localized. Sockets by English name or `identifier` are fine.
- **Enums**: read the valid values with `[i.identifier for i in T.bl_rna.properties[p].enum_items]`. Dynamic enums (`render.engine`, `view_transform`, `look`) under-report, so assign them inside `try/except TypeError` (the message lists the valid values).
- **Engines**: `BLENDER_EEVEE`, `CYCLES`, `BLENDER_WORKBENCH`. Cycles device: `scene.cycles.device = "GPU"` + preferences `compute_device_type`.
- **Evaluated data**: use `ob.evaluated_get(depsgraph)`, then `.to_mesh()`, then always `.to_mesh_clear()`. Call `view_layer.update()` before reading `matrix_world` after a change.
- **Freed data**: applying or removing a modifier, or removing an object or ID, frees it. Collect names first (`[m.name for m in ob.modifiers]`) and never touch the old Python reference afterward, because it returns garbage or crashes.
- **Never trust default names** ("Cube.001"). Keep object references, rename explicitly, and look objects up via `bpy.data.objects[name]`.
- **Scale**: 1 unit = 1 m. Apply rotation/scale (`transform_apply`) before bevels, modifiers with distances, rigging, physics, baking and export.
- **Paths**: `bpy.path.abspath("//textures/x.png")` resolves relative to the .blend. Save explicitly; use `save_as_mainfile(filepath=..., copy=True)` for backups.
- **Live sessions are the user's work**: never `read_factory_settings`, never delete data you didn't create, and save a backup copy before destructive batch edits.
- **GPU module in background**: call `gpu.init()` first (5.2+). `bgl` no longer exists.
- **Big meshes**: no per-vertex `bpy.ops`. Use numpy `foreach_get` (see references/bpy-patterns.md).

## 5.x API changes that break old tutorials/LLM memory
`action.fcurves` → channelbags · `scene.node_tree` → `scene.compositing_node_group` · `material.use_nodes` is deprecated (new materials already have nodes) · `mod["Socket_2"]` → `mod.properties.inputs.Socket_2.value` (5.2) · `BLENDER_EEVEE_NEXT` → `BLENDER_EEVEE` · Boolean `FAST` → `FLOAT` · bone layers → bone collections · `bl_info` add-ons → extensions (`blender_manifest.toml`) · `bpy.props` values are no longer dict-accessible (`scene["cycles"]`) · 5.3: compositor effects stack, glTF WebP options → compressed-image options, VSE `EXPAND` → `RIPPLE`. Full table: [references/api-changes-5x.md](references/api-changes-5x.md).

## Verify (required before saying "done")
1. Numbers, not adjectives: report tris, objects, materials, dimensions (`ob.dimensions`) and the output files written.
2. Geometry changed → run `blender-asset-qa` `qa_check.py` (z-fighting, detached parts, non-manifold, flipped normals, scale).
3. Look at it: MCP `look` (`mode="angles"`, shading `material`/`wireframe`). Headless: `blender-asset-qa/scripts/review_shots.py` renders contact sheets.
4. Re-read your own output: confirm that exported files exist and that their size is non-zero.

## References
- [references/api-changes-5x.md](references/api-changes-5x.md): 4.x→5.3 migration table. Load it when code fails with AttributeError/KeyError.
- [references/bpy-patterns.md](references/bpy-patterns.md): verified snippets for bmesh, attributes, numpy, temp_override, depsgraph, drivers, append/link, handlers and timers.




# blender-core — reference: api-changes-5x.md

> Source file: `sources/blender/blender-skills/skills/blender-core/references/api-changes-5x.md`


# bpy migration: 4.x → 5.3 (what LLM memory / old tutorials get wrong)

Each row was verified against Blender 5.2.3; the 5.3 section against 5.3.0. Format: **old → new** (version).

## Core / properties
| Old | New |
|---|---|
| `scene["cycles"]`, dict access to `bpy.props` values | attribute access only; ID-props and RNA props are separate (5.0) |
| `bpy.props` `get` without `set` for read-only | `options={'READ_ONLY'}`; `set` without `get` is an error (5.0) |
| `get_transform`/`set_transform` | new prop callbacks that keep default storage (5.0) |
| user site-packages auto-loaded | no longer loaded by default (5.1) |
| Python 3.11 | Python 3.13 (5.1) |
| — | `bpy.data.all_ids` iterates over every ID (5.2) |
| — | `gpu.init()` required for `gpu` in `--background` (5.2) |
| IDProperty nesting unlimited | capped at 1024 levels (5.2) |
| mathutils float64 buffers | float32 buffers; numpy views are non-contiguous (5.0) |

## Mesh / modeling
| Old | New |
|---|---|
| `mesh.use_auto_smooth`, `auto_smooth_angle` | removed (4.1). Use `bpy.ops.object.shade_smooth_by_angle(angle=…)` or the "Smooth by Angle" modifier asset (`shade_auto_smooth`) |
| `mesh.calc_normals_split()`, `loop.normal` | `mesh.corner_normals` (read-only), `mesh.normals_domain` (4.1) |
| custom normals need auto smooth | they work directly: `mesh.normals_split_custom_set(...)` (4.1) |
| face maps | removed. Use a boolean face attribute (4.0) |
| Boolean solver `FAST` | `FLOAT`. Solvers: `EXACT` (default), `FLOAT`, `MANIFOLD` (4.5+) (5.0) |
| per-UV-map selection, `BMLoopUV.select*` | shared `.uv_select_*` attributes; `bm.uv_select_flush()` etc. (5.0) |
| UV pin auto-creates attribute | use the `*_ensure()` functions (5.0) |
| `brush.sculpt_tool` | `brush.sculpt_brush_type` (5.0); brushes are assets (4.3) |
| `tool_settings.unified_paint_settings` | `tool_settings.sculpt.unified_paint_settings` (mode-specific) (5.0) |
| radial symmetry on tool settings | `mesh.radial_symmetry` (5.0) |
| `brush.use_airbrush/use_anchor/use_space/...` | `brush.stroke_method` enum (5.1) |
| `brush.use_automasking_*`, `automasking_*` | `brush.mesh_automasking_settings.*` (5.2) |

## Nodes
| Old | New |
|---|---|
| `ng.inputs.new()` / `ng.outputs.new()` | `ng.interface.new_socket(name, in_out='INPUT', socket_type='NodeSocketFloat')` (4.0) |
| `mod["Socket_2"] = 1.0`, `mod["Socket_2_use_attribute"]` | `mod.properties.inputs.Socket_2.value = 1.0`; `.type = "ATTRIBUTE"`; `.attribute_name` (5.2). Use `getattr(mod.properties.inputs, sock.identifier)` |
| Compare / Random Value socket identifiers | changed (5.2): look up by name, not identifier |
| `scene.node_tree`, `scene.use_nodes = True` | `scene.compositing_node_group = bpy.data.node_groups.new(n, "CompositorNodeTree")` (5.0) |
| `material.use_nodes = True` | deprecated (5.0). New materials already have Principled + Output. Same for `world.use_nodes` |
| File Output `base_path`, `file_slots`, `layer_slots` | `directory`, `file_name`, `file_output_items` (5.0) |
| `CompositorNodeGamma`, `...MixRGB`, etc. | shader-node equivalents (`ShaderNodeGamma`, `ShaderNodeMix`) (5.0) |
| Color node output "RGBA" | "Color" (5.0) |
| Principled `Subsurface`, `Specular`, `Transmission`, `Coat`/`Clearcoat`, `Sheen`, `Emission` | `Subsurface Weight`, `Specular IOR Level`, `Transmission Weight`, `Coat Weight`, `Sheen Weight`, `Emission Color` (4.0) |
| — | Principled `Thin Wall` input (5.2); `Diffuse Roughness`, `Thin Film Thickness/IOR` (4.2–4.3) |
| `SpaceNodeEditor.geometry_nodes_type` | `node_tree_sub_type` (5.0) |
| Point Density texture node | removed (5.0) |

## Materials / rendering
| Old | New |
|---|---|
| engine `BLENDER_EEVEE_NEXT` (4.2–4.5) | `BLENDER_EEVEE` (5.0) |
| `material.blend_method`, `shadow_method` | `material.surface_render_method` = `DITHERED` / `BLENDED`; `shadow_method` removed (4.2). Use `visible_shadow` on the object |
| `scene.eevee.use_gtao`, `gtao_distance` | removed; `view_layer.eevee.ambient_occlusion_distance` (5.0) |
| render pass names `DiffCol`, `Z`, ... | `Diffuse Color`, `Depth`, ... (5.0) |
| `image_settings.file_format = "FFMPEG"` alone | set `image_settings.media_type` (`IMAGE`/`MULTI_LAYER_IMAGE`/`VIDEO`) **before** `file_format` (5.0) |
| Filmic default | AgX default (4.0). Views: Standard, AgX, Khronos PBR Neutral, ACES 1.3/2.0, Filmic, ... |
| — | Cycles texture cache: `scene.render.use_texture_cache`, `use_auto_generate_texture_cache` (.tx) (5.2) |
| `bgl`, `Image.bindcode`, GLSL-source shaders | `gpu` module, `gpu.texture.from_image()` (5.0) |

## Animation / rigging
| Old | New |
|---|---|
| `action.fcurves`, `action.groups`, `action.id_root` | slotted/layered actions. `cb = anim_utils.action_ensure_channelbag_for_slot(action, slot)` → `cb.fcurves.new/ensure/find`, `cb.groups`; `slot.target_id_type` (removed in 5.0; slots since 4.4) |
| `fcurves.new(path, index, action_group)` | `cb.fcurves.new(path, index=0, group_name="")` |
| assigning `animation_data.action` was enough | also set/check `animation_data.action_slot` (auto-picked on assign if suitable) |
| `ANIM_OT_convert_legacy_action` | removed. All actions are layered (5.1) |
| `armature.layers`, `bone.layers`, bone groups | bone collections: `arm.collections.new("FK")`, `bcoll.assign(bone)`, `bone.color.palette`, `pose_bone.color` (4.0) |
| `bone.select`, `select_head/tail` | removed from Bone; use `pose_bone.select` / `edit_bone.select*` (5.0) |
| `context.space_data.action` | removed (5.0) |

## Add-ons / UI / misc
| Old | New |
|---|---|
| `bl_info` dict add-on | extension with `blender_manifest.toml` (4.2). Legacy add-ons still load |
| `UILayout.template_list(columns=)` | no effect (deprecated 5.1) |
| `UIList.layout_type = "GRID"` | removed (5.0) |
| `AssetHandle`, `context.active_file` (asset shelf) | `AssetRepresentation`, `context.asset` (5.0) |
| `GPencilStroke`, `scene.grease_pencil` (annotations) | `AnnotationStroke`, `scene.annotation` (5.0) |
| `GreasePencilv3`, `bpy.data.grease_pencils_v3` | `GreasePencil`, `bpy.data.grease_pencils` (5.0) |
| VSE `frame_final_start/end/duration` | `left_handle`, `right_handle`, `duration` (5.1; old names deprecated) |
| VSE uses `context.scene` | `context.sequencer_scene` (5.0) |
| USD export `export_textures`, `visible_objects_only` | removed (5.0) |
| `PreferencesFilePaths.active_asset_library` index == `asset_libraries` index | offset: list starts with "All Libraries", "Essentials" (5.2) |
| log output format | changed (5.0). Don't regex-parse the render progress |

## 5.3 changes (verified on 5.3.0)
| Old | New |
|---|---|
| one compositor tree per scene | effects stack `scene.compositor_effects` (`SceneCompositorEffect.node_group`, `enable_for_render`). `scene.compositing_node_group` still works: it gets/sets the **active** effect's group and creates one if none exists |
| GN Import PLY output `Mesh` | `Geometry` (point cloud for Gaussian-splat PLYs, mesh otherwise). New `GeometryNodeImportSPZ`, `bpy.ops.wm.spz_import` |
| — | `PointCloud.type` = `POINTS` / `GAUSSIAN_SPLAT` (attributes `scale`, `rotation`, `radiance:base`, `radiance:sh_N`) |
| glTF export `export_image_add_webp`, `export_image_webp_fallback` | `export_image_add_compressed_images` + `export_compressed_images_type` (`WEBP`/`KTX2`) + `export_compressed_images_fallback` |
| glTF export `at_collection_center` | `collection_center_mode` (`WORLD_ORIGIN`, `CENTER_MASS`, `OBJECT_POSITION`, `INSTANCE_OFFSET`) |
| VSE `overlap_mode` `EXPAND` | `RIPPLE` (`OVERWRITE`, `SHUFFLE` unchanged). Strips are no longer clamped to content by default (`preferences.edit.clamp_strips_by_default`) |
| VSE `sequencer.update_scene_frame_range` | deprecated: scene strips follow their scene's range |
| Rigify `pose.convert_rotation` | `bpy.ops.anim.rotation_mode_convert(mode=, bake=)`, or `ob/pose_bone.convert_rotation_mode(rotation_mode, bake=False)` |
| `con = constraints.new(type); con.name = n` | `constraints.new(type, name=n)` |
| LoopTools add-on | built in: `mesh.relax_edge_loops`, `mesh.curve_edge_loops_between_selected`, `mesh.fit_edge_loops_to_annotation`, `mesh.space_edge_loops_evenly` |
| — | `mesh.primitive_quad_sphere_add(segments=4, method="EVEN_AREA")` |
| Weight Paint defaults off | `tool_settings.use_auto_normalize`, `use_multipaint` and `mesh.use_mirror_vertex_groups` default **on**. Brush "Paint" → "Set Weight"; new default "Add Weight" |
| Grease Pencil frame duration | disabled; `insert_blank_frame(duration=)` is ignored |
| `bpy.data.all_ids` order | undocumented implementation detail; don't rely on it |
| — | `colorspace_settings.interop_id` (names still valid), `KDTree(n, dimensions=2)`, `UILayout.label_multiline()`, `window_manager.undo_stack`, `context.markers` / `selected_markers`, built-in `OpenEXR` and `opentimelineio` modules |
| — | Collection importers: `collection.importer` + `bpy.ops.collection.importer_add/importer_import` (USD only) |
| GPU backend OpenGL (Windows/Linux) | Vulkan by default. `gpu.capabilities.ray_query_support_get()` |
| Sky `sun_disc` only visible | the sun disc now also lights the scene (breaking look change). Keep `sun_disc=False` when a Sun lamp is the sun |

When something is missing: `dir(obj)`, `T.bl_rna.properties.keys()`, `T.bl_rna.functions.keys()`, or `op.get_rna_type().properties` show the truth faster than docs.




# blender-core — reference: bpy-patterns.md

> Source file: `sources/blender/blender-skills/skills/blender-core/references/bpy-patterns.md`


# bpy patterns (Blender 5.2, each block runs standalone; CI executes them)

## Create a mesh from data (fastest, no operators)
```python
import bpy
verts = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)]
me = bpy.data.meshes.new("Quad")
me.from_pydata(verts, [], [(0, 1, 2, 3)])
me.validate(); me.update()
ob = bpy.data.objects.new("Quad", me)
bpy.context.scene.collection.objects.link(ob)
```

## bmesh edit (object mode) and write back
```python
import bpy, bmesh
me = bpy.data.meshes.new("BM"); ob = bpy.data.objects.new("BM", me)
bpy.context.scene.collection.objects.link(ob)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.05, segments=2, affect="EDGES", profile=0.5)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
bm.to_mesh(me); bm.free()
```
In Edit Mode use `bm = bmesh.from_edit_mesh(me)` … `bmesh.update_edit_mesh(me)` and don't free it.

## numpy bulk read/write (100x faster than Python loops)
```python
import bpy, numpy as np
me = bpy.data.meshes.new("NP"); me.from_pydata([(0,0,0),(1,0,0),(0,1,0)], [], [(0,1,2)])
co = np.empty(len(me.vertices) * 3, dtype=np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3); co[:, 2] += 0.5
me.vertices.foreach_set("co", co.ravel()); me.update()
```

## Generic attributes (float/int/bool/color on any domain)
```python
import bpy
me = bpy.data.meshes.new("Attr"); me.from_pydata([(0,0,0),(1,0,0),(0,1,0)], [], [(0,1,2)])
a = me.attributes.get("mask") or me.attributes.new("mask", "FLOAT", "POINT")
a.data.foreach_set("value", [0.0, 0.5, 1.0])
col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
me.color_attributes.active_color = col
```

## Operator with context override (works headless)
```python
import bpy
me = bpy.data.meshes.new("Ov"); me.from_pydata([(0,0,0),(1,0,0),(0,1,0)], [], [(0,1,2)])
ob = bpy.data.objects.new("Ov", me); bpy.context.scene.collection.objects.link(ob)
ob.modifiers.new("Weld", "WELD")
with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob],
                               selected_editable_objects=[ob]):
    assert bpy.ops.object.modifier_apply(modifier="Weld") == {"FINISHED"}
```

## Evaluated mesh (modifiers applied) without changing the object
```python
import bpy
me = bpy.data.meshes.new("Ev"); me.from_pydata([(0,0,0),(1,0,0),(0,1,0)], [], [(0,1,2)])
ob = bpy.data.objects.new("Ev", me); bpy.context.scene.collection.objects.link(ob)
ob.modifiers.new("Sub", "SUBSURF").levels = 2
dg = bpy.context.evaluated_depsgraph_get()
eo = ob.evaluated_get(dg); tmp = eo.to_mesh()
n_faces = len(tmp.polygons)
eo.to_mesh_clear()
baked = bpy.data.meshes.new_from_object(eo)  # persistent copy, if you need one
```

## Materials: find nodes by type, link textures
```python
import bpy
mat = bpy.data.materials.new("M")            # already has Principled + Output (5.0+)
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.new("Base", 64, 64)
tex.image.colorspace_settings.name = "sRGB"   # data maps: "Non-Color"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.6
```

## Geometry Nodes modifier inputs (5.2 RNA API)
```python
import bpy
ng = bpy.data.node_groups.new("GN", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
sock = ng.interface.new_socket("Scale", in_out="INPUT", socket_type="NodeSocketFloat")
gi, go = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
ng.links.new(gi.outputs["Geometry"], go.inputs["Geometry"])
me = bpy.data.meshes.new("G"); ob = bpy.data.objects.new("G", me)
bpy.context.scene.collection.objects.link(ob)
mod = ob.modifiers.new("GN", "NODES"); mod.node_group = ng
getattr(mod.properties.inputs, sock.identifier).value = 2.0
```

## Keyframes with slotted actions (5.0+)
```python
import bpy
from bpy_extras import anim_utils
ob = bpy.data.objects.new("Anim", None); bpy.context.scene.collection.objects.link(ob)
act = bpy.data.actions.new("Anim_Move")
ob.animation_data_create(); ob.animation_data.action = act
slot = ob.animation_data.action_slot or act.slots.new(id_type="OBJECT", name=ob.name)
ob.animation_data.action_slot = slot
cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
for i in range(3):
    fc = cb.fcurves.ensure("location", index=i, group_name="Object Transforms")
    fc.keyframe_points.insert(1, 0.0); fc.keyframe_points.insert(24, 2.0 if i == 0 else 0.0)
```
The simple route works too: `ob.keyframe_insert("location", frame=1)` creates the action and slot.

## Drivers
```python
import bpy
ob = bpy.data.objects.new("Drv", None); bpy.context.scene.collection.objects.link(ob)
ctl = bpy.data.objects.new("Ctl", None); bpy.context.scene.collection.objects.link(ctl)
fc = ob.driver_add("location", 2)
d = fc.driver; d.type = "SCRIPTED"
v = d.variables.new(); v.name = "x"; v.type = "TRANSFORMS"
v.targets[0].id = ctl; v.targets[0].transform_type = "LOC_X"; v.targets[0].transform_space = "LOCAL_SPACE"
d.expression = "x * 0.5"
```
Prefer simple expressions (`var`, `x*0.5`, `max(a,b)`), which run without Python auto-exec. Use `d.type="SUM"/"AVERAGE"` when possible.

## Append / link from another .blend
```python
import bpy, os, tempfile
src = os.path.join(tempfile.gettempdir(), "bas_lib.blend")
bpy.data.materials.new("LibMat").use_fake_user = True
bpy.data.libraries.write(src, {bpy.data.materials["LibMat"]}, fake_user=True)
with bpy.data.libraries.load(src, link=False) as (data_from, data_to):  # link=True to link
    data_to.materials = [n for n in data_from.materials if n == "LibMat"]
```
Linked objects need a library override to be edited: `ob.override_hierarchy_create(scene, view_layer)`.

## Collections and safe naming
```python
import bpy
def ensure_collection(name, parent=None):
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    parent = parent or bpy.context.scene.collection
    if col.name not in parent.children:
        parent.children.link(col)
    return col
ob = bpy.data.objects.new("SM_Crate", None)
ensure_collection("Export").objects.link(ob)
```

## Apply transforms without selection juggling
```python
import bpy
from mathutils import Matrix
me = bpy.data.meshes.new("T"); me.from_pydata([(0,0,0),(1,0,0),(0,1,0)], [], [(0,1,2)])
ob = bpy.data.objects.new("T", me); bpy.context.scene.collection.objects.link(ob)
ob.scale = (2, 2, 2); ob.rotation_euler = (0, 0, 1.0)
bpy.context.view_layer.update()
loc, rot, sca = ob.matrix_basis.decompose()
ob.data.transform(Matrix.LocRotScale(None, rot, sca))   # bake rot+scale into mesh
ob.matrix_basis = Matrix.Translation(loc)
```
For multi-user mesh data, call `ob.data = ob.data.copy()` first, or every user gets transformed.

## Handlers and timers (live sessions / add-ons)
```python
import bpy
def on_frame(scene, depsgraph=None):
    pass
bpy.app.handlers.frame_change_post.append(on_frame)
bpy.app.handlers.frame_change_post.remove(on_frame)
bpy.app.timers.register(lambda: None, first_interval=0.5)  # return float to repeat, None to stop
```

## Render a still headless
```python
import bpy, os, tempfile
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.render.resolution_x = sc.render.resolution_y = 64
sc.render.image_settings.media_type = "IMAGE"; sc.render.image_settings.file_format = "PNG"
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
cam.location = (0, -5, 0); cam.rotation_euler = (1.5708, 0, 0); sc.camera = cam
sc.render.filepath = os.path.join(tempfile.gettempdir(), "bas_still.png")
bpy.ops.render.render(write_still=True)
```




# blender-environment-kits

> Source file: `sources/blender/blender-skills/skills/blender-environment-kits/SKILL.md`


---
name: blender-environment-kits
description: Game environments in Blender 5.3 - terrain from noise or heightmaps (erosion, terraces, play areas, slope/height materials, 16-bit heightmaps + splat maps for UE/Unity), biome scatter by slope/height/mask with Poisson spacing, modular kit metrics and validation (grid, pivots, seams, texel density). Use for levels, landscapes, forests, modular buildings, dungeons.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Environment kits

The execution model is in `blender-core`. Custom GN tools are in `blender-geometry-nodes`, materials in `blender-texturing` (trims, vertex blends), and mood/weather in `blender-time-of-day`/`blender-weather-fx`.

## One call each
```
scripts/terrain.py -- --size 400 --res 513 --height 60 --type ridged --erosion 30 --flatten 0 0 40 --material
scripts/terrain.py -- --heightmap //hm.png --size 1000 --res 1009 --height 120 --export-splat //T_Splat.png
scripts/scatter.py -- --target Terrain --collection Trees --density 0.02 --min-distance 5 --max-slope 25 --height-max 45
scripts/scatter.py -- --target Terrain --collection Rocks --density 0.05 --max-slope 70 --align 0.8 --name ENV_Rocks
scripts/kit_check.py -- --objects SM_Wall_4m SM_Floor_4m SM_Door_4m --grid 0.5 --fix
```

## Terrain (terrain.py)
- Grid of `--res`² verts over `--size` m. Use **2^n + 1** for Unity (513/1025/2049, `.raw` 16-bit LE) and UE Landscape's recommended sizes (505/1009/2017/4033, 16-bit PNG). Above 1025, tile it.
- `--type fbm` (rolling), `ridged` (mountains), `hills` (hetero terrain). `--scale` = feature size m. `--erosion N` = thermal erosion steps (talus 33°): slopes relax and debris fills valleys. `--terrace` m = stepped flats. `--flatten X Y R` = a level play/build area blended back with a smoothstep.
- Writes `ENV_Slope` (deg/90) and `ENV_Height` (0–1) point attributes. `--material` builds grass/rock/snow from them: rock above 35°, snow above 75% height on slopes below ~40°, with noise-broken edges.
- Engines: `--export-heightmap` (PNG = 16-bit gray, `.raw` = 16-bit little-endian, row 0 = −Y edge; flip vertically in Unity if mirrored) plus `heightmap_z_scale_m` for the import Z scale. `--export-splat` = 16-bit RGBA weights (R grass, G rock, B snow, sum 1) for terrain layers. Both are written Raw (no display transform): measured round-trip error < 0.001.

## Scatter (scatter.py)
- One GN modifier per layer: Poisson disk (`--density` per m² max, `--min-distance` m), kept where the **interpolated surface normal** is within `--max-slope` and Z is inside `--height-min/max` (object space). `--mask` = vertex group or float attribute as density factor (paint it, or use `ENV_Height`).
- Collection children are instanced at their own origins with random yaw, `--scale` range, and `--align` (0 = upright trees, 0.6–1 = rocks hugging the slope). The source collection is excluded from the view layer.
- The result checks every instance against the real surface (`slope_max_deg`, `height_range`) and counts per source. Instances stay instances. `--realize` only when an exporter or boolean needs real mesh.
- Densities: forest trees 0.01–0.05/m² (min distance 4–8 m), bushes 0.05–0.2, rocks 0.01–0.1, grass clumps 2–20/m² (near camera only). Layer big → small: trees, then bushes masked away from trunks, then grass.
- Engines: glTF `export_gpu_instances=True` (EXT_mesh_gpu_instancing), or `--export-points file.json` (world transforms, Z-up m, wxyz quats) for UE foliage/PCG or Unity instancing scripts. FBX needs realized geometry or one object per instance.

## Modular kits (kit_check.py)
- **Metrics first**: pick a grid (0.5 m snap, 1/2/4 m modules) and keep it everywhere. Walls 3–4 m tall interior (player ~1.8 m eye 1.6 m, doors ≥ 1 × 2.2 m), floors 4 × 4 m, stairs 0.18 m rise / 0.28 m run. UE works in cm (×100 on import), Unity in m.
- **Pivot** convention (`--pivot corner` default, `bottom-center`, `center`) so pieces snap by increments. Footprint lengths are multiples of the grid. Thinner-than-a-cell dims (wall thickness, trims) may be off-grid.
- Open edges only on the piece's outer faces (seams); holes inside are errors. Seam verts must be on the grid so neighbours weld visually. Texel density within 25% of the kit median (`--texture` px). `SM_` names (`--prefix`).
- `--fix` applies rotation/scale and moves each origin to the pivot without moving geometry. Linked duplicates share mesh data, so fix the source once.
- Break repetition with trims and decals (`blender-texturing`), vertex-color blends, and rotated/mirrored variants (mirrors flip normals, so check with `blender-asset-qa`). Hide seams with trim pieces over joints.

## Gotchas
- Apply terrain/kit scale before scattering. Densities and slopes are world-based.
- Scatter height is in the target's object space. Keep terrains at the origin or offset `--height-*`.
- Huge Poisson counts are slow. Scatter per tile/area, or lower the density in the viewport and raise it for renders.
- Validate terrain + scatter with `blender-asset-qa` (floating instances on cliffs, z-fighting decals) and `blender-game-optimization` (instances, LODs, draw calls).




# blender-export-pipelines

> Source file: `sources/blender/blender-skills/skills/blender-export-pipelines/SKILL.md`


---
name: blender-export-pipelines
description: Export from Blender 5.3 with verified presets - Roblox (FBX/glTF, cages, R15, SurfaceAppearance), Unity (FBX, Humanoid), Unreal (FBX skeletal, Nanite, UCX), Godot/web (GLB, meshopt/Draco, WebP), USD. Scale/axes, smoothing, tangents, leaf bones, clips, batch export, post-export verification. Use whenever an asset leaves Blender.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Export Pipelines

The execution model is in `blender-core`. Run `blender-asset-qa` (and `blender-game-optimization` for budgets) **before** exporting.

## One call
```
scripts/export_asset.py -- --preset unreal_skeletal --objects SK_Hero --out //export/SK_Hero.fbx
scripts/export_asset.py -- --preset web --collection Export --out //export/scene.glb
scripts/export_asset.py -- --preset unity --objects SM_A SM_B SM_C --batch --out //export/x.fbx   # one file each, at origin
```
Presets: `roblox`, `roblox_gltf`, `unity`, `unity_skeletal`, `unreal`, `unreal_skeletal`, `godot`, `web`, `gltf`, `usd`. Pass any exporter kwarg with `--set key=value`. Every preset is tested with a round-trip that keeps scale and avoids a 100× armature scale.

## Engine reference (load only the one you need)
- [references/roblox.md](references/roblox.md): MeshParts, avatar bodies (R15), accessories, layered clothing cages, SurfaceAppearance, limits
- [references/unity.md](references/unity.md): FBX settings, Humanoid rigs, URP/HDRP maps, animation clips
- [references/unreal.md](references/unreal.md): static/skeletal FBX, root bone, collision UCX, LODs, Nanite, ORM/DirectX
- [references/godot-web.md](references/godot-web.md): glTF/GLB, import suffixes, three.js/Babylon, compression, KHR extensions

## Universal pre-export checklist
1. **Scale**: scene unit scale 1.0, objects at scale 1, rotation applied (except intentional object transforms). The presets handle unit conversion.
2. **Pivot/origin** where the engine expects it: props at the bottom-center, characters at the world origin between the feet, facing **-Y** (Blender front). Every preset converts that to the engine's forward.
3. **Modifiers**: the presets export the evaluated mesh. Mirror, bevel and weighted normals are kept; booleans become real geometry.
4. **Normals**: custom/weighted normals export. Smooth shading, plus hard edges marked sharp.
5. **Triangulation**: FBX presets triangulate (`use_triangles`) so the bake and engine tangents match. glTF always triangulates.
6. **Materials**: image-texture → Principled chains only, with names `M_*` and textures `T_*`. Procedural nodes don't export, so bake them first.
7. **Armature**: deform bones only, no leaf bones, rest pose = bind pose, 4 weights per vertex max, and the root at the origin.
8. **Animation**: one action per clip, named `Rig_Clip`. Bake constraints/IK to keys (`blender-animation`). FBX exports the active/NLA action per preset settings; glTF `ACTIONS` mode exports every action that has a slot for the armature.
9. **Naming**: unique, ASCII, no spaces. Engines key materials/meshes by name across reimports.

## Format choice
| Need | Format |
|---|---|
| Unity, Unreal (most stable for skeletal) | FBX |
| Godot, web, Roblox (supported), Unreal 5.x Interchange, Blender↔Blender | glTF 2.0 (`.glb`) |
| Film/VFX, Omniverse, Apple AR (`.usdz`), layout interchange | USD |
| Static geometry for printing/CAD | OBJ / STL (`wm.obj_export`, `wm.stl_export`) |
| Point caches / deforming sims | Alembic (`wm.alembic_export`) |

## Verify after export (required)
- The script returns `ok`, the file size, and for `.glb` a parsed summary (meshes, materials, images, animations, skins, tris, extensions). Compare it with what you expected.
- For FBX/USD: re-import into an empty scene (`import_scene.fbx` / `wm.usd_import`) and check `dimensions`, the armature scale (must be 1, not 100) and the action count.
- In the engine: scale against a reference (UE mannequin 180 cm, Unity capsule 2 m, Roblox character 5 studs), normals/smoothing, the normal map's green channel, and animation root motion.

## Collection exporters (re-export in one click, 4.2+)
See `blender-scene-setup`: `collection.exporters` stores the format + settings per collection, and `bpy.ops.wm.collection_export_all()` re-exports everything.

## Gotchas
- FBX `use_tspace` fails silently on n-gons. Triangulate first (the presets do).
- `bake_space_transform` (Apply Transform) is experimental. Use it for Unity static meshes only, never with armatures.
- glTF exports **actions** linked through slots/NLA. An action with no user on the armature is skipped (`export_animation_mode` options: `ACTIONS`, `ACTIVE_ACTIONS`, `NLA_TRACKS`, `SCENE`, `BROADCAST`).
- glTF needs image textures in PNG/JPEG/WebP. EXR/TIFF get converted (`export_image_format`).
- 5.3 glTF: `export_image_add_webp`/`export_image_webp_fallback` became `export_image_add_compressed_images` + `export_compressed_images_type` (`WEBP`/`KTX2`) + `export_compressed_images_fallback`. `at_collection_center` became `collection_center_mode`. Point clouds export (`export_pointclouds`).
- Linked library data exports fine, but make it local or override it if you need to modify it first.
- Shape keys: FBX exports them as blendshapes, glTF as morph targets (`export_morph`). Modifiers before the Armature modifier can block shape-key export in FBX (apply them first).




# blender-export-pipelines — reference: godot-web.md

> Source file: `sources/blender/blender-skills/skills/blender-export-pipelines/references/godot-web.md`


# Godot 4.x and Web (glTF 2.0)

## glTF basics (presets `godot`, `web`, `gltf`)
- `.glb` (binary, embedded textures) for delivery, `.gltf` + bin + images for debugging. Y-up, meters, right-handed. The exporter converts Blender Z-up automatically.
- Supported material: Principled BSDF → `pbrMetallicRoughness` (metallicRoughness texture: **G = roughness, B = metallic**; occlusion R via the "glTF Material Output" group → ORM in one texture), normal (OpenGL), emissive (+ `KHR_materials_emissive_strength`), alpha (OPAQUE/MASK/BLEND).
- Extensions the Blender exporter can write: `KHR_materials_transmission`, `_volume`, `_ior`, `_specular`, `_clearcoat`, `_sheen`, `_iridescence`, `_anisotropy`, `_dispersion`, `_emissive_strength`, `KHR_texture_transform`, `KHR_lights_punctual`, `KHR_mesh_quantization`, `EXT_mesh_gpu_instancing`, `EXT_texture_webp`, `KHR_draco_mesh_compression`, `EXT/KHR_meshopt_compression`.
- Custom properties → glTF `extras` (`export_extras=True`), which Godot exposes as metadata.

## Godot 4 import
- Drop `.glb` (or `.blend`, if the Blender path is set in Godot's settings; it converts via glTF) into the project.
- Name suffixes on objects (Godot import hints): `-col` (mesh + static collision), `-colonly` (collision only, mesh removed), `-convcolonly` (convex), `-rigid` (RigidBody), `-navmesh`, `-noimp` (skip), `-loop`/`-cycle` on animation names (loop). Use them on Blender object names, e.g. `Crate-colonly`.
- Animations: each action → AnimationPlayer clip. Godot retargets humanoids via SkeletonProfileHumanoid (Bone Map in import dock).
- LOD: Godot auto-generates mesh LODs on import (`meshes/generate_lods`). No manual LODs needed.
- Lightmaps: enable "Light Baking: Static Lightmaps" on import to auto-unwrap UV2, or provide one.

## Web (three.js, Babylon.js, model-viewer, R3F)
- Preset `web`: GLB + **meshopt** compression (`EXT_meshopt_compression`, or `KHR_meshopt_compression` via `--set export_meshopt_extension=KHR_meshopt_compression`) + **WebP** textures (q85). `--draco` switches to Draco (smaller for static, slower decode; needs the DRACOLoader).
- Budgets: hero model ≤ 2–5 MB GLB, total scene ≤ 10–20 MB, textures 1–2k, ≤ 50–100 draw calls on mobile web.
- KTX2/Basis textures (big GPU memory savings), 5.3+ in Blender: `--preset web --set export_image_add_compressed_images=true export_compressed_images_type=KTX2` (writes `KHR_texture_basisu`; add `export_compressed_images_fallback=true` for a PNG fallback).
- Further compression outside Blender: `gltf-transform optimize in.glb out.glb --texture-compress ktx2`, `gltfpack -cc -tc` (the Blender exporter can call gltfpack: `export_use_gltfpack`).
- three.js: `GLTFLoader` + `MeshoptDecoder`/`DRACOLoader`/`KTX2Loader`. Set `renderer.outputColorSpace = SRGBColorSpace` and tone mapping (`AgX`/`Neutral`) to match Blender's view transform (Khronos PBR Neutral ↔ `NeutralToneMapping`).
- Validate with the Khronos glTF Validator and view in https://gltf-viewer.donmccurdy.com or model-viewer.




# blender-export-pipelines — reference: roblox.md

> Source file: `sources/blender/blender-skills/skills/blender-export-pipelines/references/roblox.md`


# Roblox (Creator Hub specs, verified 2026-10)

## Units and export
- 1 stud ≈ 0.28 m. Default R15 character ≈ 5 studs tall.
- Blender FBX: **Apply Scalings = FBX Unit Scale**, every other scale 1.0, Path Mode **Copy** + **Embed Textures**, **Add Leaf Bones off**, Bake Animation **off** unless exporting a clip. That's preset `roblox`.
- Alternatives from the docs: Transform Scale 0.01, or scene Unit Scale 0.01 (the docs warn this causes Blender issues).
- glTF (`.gltf/.glb`) is supported and needs no scale tricks: preset `roblox_gltf`.
- The Roblox docs recommend Unit System None + Rotation Degrees in Blender to "match studs". Optional; keep Metric if you rely on the presets.
- **One animation per exported file.** Export each clip separately.

## Mesh rules (all MeshParts)
- ≤ **20,000 triangles per mesh**. Watertight, no holes/backfaces, no zero thickness, quads preferred, no n-gons.
- **One UV set**, all UVs inside 0–1 (overlaps allowed).
- Use `blender-asset-qa --profile roblox`.
- `RenderFidelity=Automatic` creates LODs, so don't ship LOD meshes. Set `CollisionFidelity` (Box/Hull/Default/PreciseConvexDecomposition) on simple parts.

## Textures / SurfaceAppearance
- Maps: `ColorMap` (RGB + alpha), `NormalMap` (**OpenGL, tangent space**, flat = 127,127,255), `MetalnessMap` (8-bit gray), `RoughnessMap` (8-bit gray), `EmissiveMaskContent` (8-bit gray) + `EmissiveTint`/`EmissiveStrength`. No packed ORM, so export separate grayscale maps.
- Max 4096²; PBR maps are commonly limited to 1024². Size guidance: 5×5 studs → 256², 10×10 → 512², 20×20 → 1024². Marketplace max 2048².
- `AlphaMode`: Overlay (default; alpha shows the part color), Transparency (cutout/blend), TintMask (alpha = where `Color` tints), Opaque.
- Files: PNG/JPG/TGA/BMP. Upload via Studio (`AssetService:CreateAssetAsync` for batch).

## Rigging (any skinned mesh)
- Freeze bones: scale 1, rotation 0. Root bone at 0,0,0. ≤ **4 influences per vertex**, **no weights on Root**, symmetric weights.
- `blender-character-rigging` → `rig_check.py --profile roblox`.

## Avatar character bodies (R15)
- 15 meshes named `<Part>_Geo`: Head, UpperTorso, LowerTorso, Left/Right UpperArm, LowerArm, Hand, UpperLeg, LowerLeg, Foot. Each is watertight and capped at the joints.
- Facing **+Z, up +Y** in Roblox space (Blender preset conversion: front = -Y in Blender). Pose: I/A/T. Pivots at 0,0,0.
- Tri budgets: DynamicHead 4,000, Torso 1,750, each Arm/Leg 1,248, total **10,742**.
- Body scale (studs, X/Y/Z): min 1.35/3.6/0.7. Max Normal 8.6/9.5/2.25, Slender 6/9.5/2, Classic 8/9.1/2.
- Skeleton: `Root > HumanoidRootNode > LowerTorso > UpperTorso > (Head, arms)`, legs from LowerTorso. Root and LowerTorso at the origin. Up to 37 optional bones (Spine, Chest, Clavicles, fingers...) need `HumanoidRigDescription`.
- Attachments (empties) with `_Att` suffix: FaceCenter, FaceFront, Hat, Hair (head); Left/RightCollar, Neck, BodyBack, BodyFront (UpperTorso); Root (0,0,0), WaistFront/Back/Center (LowerTorso); Left/RightShoulder, Left/RightGrip; Left/RightFoot.
- Each body part needs an **outer cage** `<Part>_OuterCage`. Don't delete cage verts or change cage UVs.
- Marketplace: opaque body parts, ≥50% bounding-box fill, Material Plastic, VertexColor 1,1,1. Skin-tone areas transparent in the ColorMap.
- Dynamic heads: FACS poses as animation/shape data (see the Creator Hub "dynamic heads" page). Map ARKit-style shapes with `blender-facial-shapekeys`.

## Accessories and layered clothing
- Rigid accessories: ~4,000 tris max. Layered clothing: 4,000 tris max. Texture ≤ 1024² recommended.
- Layered clothing needs `<Name>_InnerCage` + `<Name>_OuterCage`, built from the Roblox template cages (same vert count/order/UVs as the template). The inner cage hugs the body, the outer cage hugs the clothing surface.
- Skin the clothing to the R15 rig (same bone names). Cages stay unskinned or follow the rig per template.
- Validate in Studio with the Accessory Fitting Tool.




# blender-export-pipelines — reference: unity.md

> Source file: `sources/blender/blender-skills/skills/blender-export-pipelines/references/unity.md`


# Unity (2022 LTS / Unity 6)

## FBX settings (presets `unity`, `unity_skeletal`)
- Apply Scalings **FBX All**, Forward **-Z**, Up **Y**. Static meshes: **Apply Transform** (`bake_space_transform=True`), which removes the -90° X rotation and the 100 scale on root objects. Never use it with armatures. Skeletal: Apply Transform off, and in Unity enable **Bake Axis Conversion** in the Model importer if the root shows a -90° X rotation.
- Smoothing: Face. Triangulate on (stable tangents). Leaf bones off. Deform bones only.
- Unity importer: Model tab Scale Factor 1, Convert Units on. Normals = Import, Tangents = Import (or Calculate Mikktspace).

## Humanoid (Mecanim) rigs
- Minimum 15 bones: Hips, Spine, Head, Upper/Lower legs, Feet, Upper/Lower arms, Hands. Chest, Neck, Shoulders, Toes, fingers and eyes are optional.
- Bind pose in **T-pose** (Unity can enforce it in Configure Avatar). Hips is the root of the deform hierarchy. An extra `root` bone above Hips is fine for root motion.
- Clean names (`.L/.R` map fine, or Rigify `DEF-*` after export with deform-only). Avoid twist bones parented out of chain; Unity ignores them for retargeting but they still skin.
- Root motion: animate the `root`/Hips; in the clip import settings, set Root Transform Rotation/Position "Based upon" Original/Body Orientation.

## Animation clips
- Export all actions in one FBX (`--set bake_anim_use_all_actions=true`) or one FBX per clip (`Hero@Run.fbx` naming lets Unity share the avatar). Loop: match first/last frames, set Loop Time in Unity.
- Blendshapes export as FBX shape keys (Model tab: Import BlendShapes; Blend Shape Normals: Calculate).

## Materials
- Unity doesn't build PBR materials from FBX usefully. Recreate them in Unity, or use extract + remap.
- URP Lit: BaseMap (sRGB), NormalMap (OpenGL), Metallic map: **R = Metallic, A = Smoothness** (smoothness = 1 − roughness). Occlusion separate.
- HDRP Lit: MaskMap **R = Metallic, G = AO, B = Detail mask, A = Smoothness**.
- Build the packed maps in Blender (`blender-texture-baking` → numpy channel pack) or in Unity with a packing tool.

## Other
- Lightmap UV2: ship one (`uv_pack.py --lightmap`) or tick "Generate Lightmap UVs".
- LOD: name meshes `X_LOD0/1/2`. Unity auto-creates a LOD Group from the suffixes.
- glTF in Unity needs a package (glTFast). FBX remains the default.




# blender-export-pipelines — reference: unreal.md

> Source file: `sources/blender/blender-skills/skills/blender-export-pipelines/references/unreal.md`


# Unreal Engine 5.x

## FBX settings (presets `unreal`, `unreal_skeletal`)
- Scene unit scale 1.0 (meters). Apply Scalings **FBX Units Scale**: the unit goes into the FBX header, so UE converts to cm **without** a 100× scale on the armature/root bone. A root bone that imports with scale 100 means the wrong apply-scale mode was used.
- Forward -Z / Up Y (UE converts the axis system). Smoothing **Face** (avoids the "no smoothing groups" warning). Triangulate on. Tangents on.
- Skeletal: **Add Leaf Bones off**, **Only Deform Bones on**, armature node type Null. If the armature object is named `Armature`, UE drops it and the first bone becomes the root. Otherwise the object becomes an extra root bone, so name the object `root` if you want that explicitly.
- UE 5.4+ also imports glTF/USD through Interchange. FBX remains the most battle-tested path for skeletal meshes.

## Skeleton conventions
- Mannequin (UE5 Manny/Quinn) hierarchy: `root > pelvis > spine_01..05 > neck_01..02 > head`, `clavicle_l/r > upperarm > lowerarm > hand`, `thigh > calf > foot > ball`, plus twist/IK bones. Matching the names and bone orientation lets the IK Retargeter auto-map them.
- The UE Mannequin's skeletal mesh faces **+Y** in its asset space (the Character Blueprint rotates the mesh -90° to face +X). After the first import, compare your mesh with the Mannequin in the Skeletal Mesh editor. If they differ, rotate the armature ±90° around Z in Blender, apply, and re-export, so retargeting and root motion line up.
- Bone orientation: Blender bones are Y-along. If you need UE-style X-along bones for engine-side tools, set `primary_bone_axis="X"`, `secondary_bone_axis="-Y"` with `--set`.

## Static meshes
- Collision: `UCX_<MeshName>_00` (convex, ≤ 255 verts, not overlapping), `UBX_` boxes, `USP_` spheres, `UCP_` capsules, exported in the same FBX as the mesh.
- LODs: `<Mesh>_LOD0..N` in one FBX, with "Import Mesh LODs" enabled, or let UE auto-generate them.
- Lightmap UV: UE can generate one (Generate Lightmap UVs). Ship UV2 only for hand-made lightmaps.
- Sockets: empties named `SOCKET_<Name>` parented to the mesh.

## Nanite (static, UE 5.0+; skinned meshes experimental in 5.5+)
- Ship dense geometry directly (millions of tris). No LODs, no normal-map bake needed for geometric detail. Keep UV seams sensible (Nanite's error metric respects them).
- Opaque and masked materials are supported. Translucency isn't. Small/thin meshes (foliage) need care (Preserve Area option).
- Enable on import ("Build Nanite") or per asset.

## Materials and textures
- BaseColor (sRGB), Normal (**DirectX**: bake with `--directx`, or tick "Flip Green Channel" on the texture), **ORM** (R=AO, G=Roughness, B=Metallic; uncheck sRGB, compression Masks).
- Name textures `T_<Asset>_BC/_N/_ORM`. Materials become `M_` and instances `MI_`.

## Animation
- One action per clip. FBX exports the active action, NLA strips, or all actions (`bake_anim_use_all_actions`). Import the animation FBX against the existing Skeleton asset.
- Root motion: animate the `root` bone (not the armature object). Enable Root Motion on the anim sequence.
- Morph targets come from shape keys. Enable "Import Morph Targets".




# blender-facial-shapekeys

> Source file: `sources/blender/blender-skills/skills/blender-facial-shapekeys/SKILL.md`


---
name: blender-facial-shapekeys
description: Facial rigs and shape keys in Blender 5.3 - ARKit 52 blendshapes, visemes for lip-sync, sculpting expressions, splitting symmetric shapes into Left/Right, mirroring, corrective and combination shapes, drivers and control rigs, bone+blendshape hybrids, export to engines (Unity, Unreal, Roblox dynamic heads, VRM/web). Use for faces, expressions, lip-sync, or any shape-key work.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Facial Rig & Shape Keys

The execution model is in `blender-core`. The body rig is in `blender-character-rigging`.

## Choose the approach
| Approach | Use | Notes |
|---|---|---|
| **Blendshapes (ARKit 52)** | games, VTubers, mocap (iPhone/Live Link Face), web/VRM | the industry interchange set; each shape is sculpted |
| **Bones** (jaw, eyes, lids, brows, lips) | stylized, low memory, mobile | jaw + eyes as bones are almost always right |
| **Hybrid** | most production game heads | jaw/eye/tongue bones + blendshapes for everything soft |
| **Rigify face** (`human` metarig) | film-style keyframe animation inside Blender | 100+ face bones, heavy for engines |

## Procedure (blendshapes)
1. The head mesh needs clean loops around the eyes and mouth (`blender-retopology-uv`), with eyes, teeth and tongue as separate objects parented or weighted to bones.
2. `scripts/shapekeys.py -- --mesh Head --create arkit` (or `--create visemes` for the 15 Oculus visemes) creates empty, correctly named keys.
3. Sculpt each key (live: sculpt mode on the active key, `use_shape_key_edit_mode`). Symmetric expressions can be sculpted once, then `--split eyeBlink` gives `eyeBlinkLeft/Right` with a soft blend across X=0 (`--falloff` m).
4. `--mirror browDownLeft` builds `browDownRight` (topology-independent mirror).
5. `--report` lists unsculpted keys, the max offset per key, and missing ARKit names. A shape is done only when every key moves and nothing is left over.
6. Optional: `--drivers FaceCtrl` adds a controller with 0–1 custom properties driving each key, for keyframing in Blender.
7. Check the extremes and **combinations** (jawOpen + mouthSmile, eyeBlink + eyeSquint) with `look`. Fix them with corrective combination keys driven by the product of two keys.

## Shape key rules
- Shapes are **deltas from Basis**. Never change the Basis topology after creating keys (adding or removing verts destroys every key).
- One action per key. No head or neck movement inside face keys (bones do that). Keep eyelids sliding over the eye surface, not through it (check with `blender-asset-qa` zfighting on lid/eye).
- Range 0–1. `slider_max` can be raised for exaggeration, but engines clamp to 0–1.
- Relative keys (`use_relative=True`, the default) are the only kind that exports.
- Name exactly per spec (case-sensitive): `eyeBlinkLeft`, not `EyeBlink_L`. Engines map by name.
- Keys on meshes with Subdivision: sculpt at level 0, and keep the subdivision modifier **after** the shape keys (they're evaluated first anyway).
- Applying modifiers on a mesh with shape keys fails. Use `modifier_apply_as_shapekey` for deform modifiers, or apply them before creating keys.

## Correctives and combination shapes
- Corrective for a bone pose: sculpt in the posed state, then drive with a `TRANSFORMS` variable (`ROT_X`, `LOCAL_SPACE`, mapped to 0–1).
- Combination: key `jawOpen_mouthSmile` with driver `SCRIPTED` expression `a*b`, from the two key values (`SINGLE_PROP` `key_blocks["jawOpen"].value`). Simple expressions don't need Python auto-run.

## Engine notes
- **Unity**: FBX blendshapes. In the Model importer, set Blend Shape Normals = Calculate (or Import if smoothing was exported). ARKit names map to the AR Foundation face-tracking samples.
- **Unreal**: morph targets ("Import Morph Targets"). Live Link Face / MetaHuman Animator use ARKit names, and the Pose Asset maps the curves. No leaf bones.
- **Roblox dynamic heads**: FACS-based poses with Roblox-specific names, authored as animation frames on a head rig (Creator Hub "Dynamic heads" spec). Build from the official Blender template. ARKit sculpts can be reused by renaming/mapping. Head ≤ 4,000 tris.
- **VRM / web (three-vrm, ReadyPlayerMe-style)**: ARKit 52 + visemes as glTF morph targets (`export_morph=True`). Keep the morph-normal export on only if shading needs it (it doubles the size).
- Drop unused keys before export. Every key costs memory per vertex (glTF sparse accessors help).

## Gotchas
- `ob.shape_key_add(from_mix=False)` copies the Basis. `from_mix=True` bakes the current mix (useful for combos, dangerous by accident).
- `shape_key_mirror(use_topology=False)` needs a mesh symmetric on X. Run it on the **active** key (the script handles this).
- Driver variables on shape keys use the Key ID (`ob.data.shape_keys`), not the mesh: `fc = kb.driver_add("value")`.




# blender-game-optimization

> Source file: `sources/blender/blender-skills/skills/blender-game-optimization/SKILL.md`


---
name: blender-game-optimization
description: Optimize Blender assets for real-time engines - triangle/material/texture/bone budgets per platform (mobile, Roblox, web, VR, console, PC), LOD chains, decimation modes, mesh cleanup, draw-call reduction (material merging, atlases, trim sheets), instancing, vertex-split costs, collision proxies, texture memory. Use when an asset is too heavy, before export, or when targeting a platform budget.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Game Optimization

The execution model is in `blender-core`. Always re-run `blender-asset-qa` after optimizing.

## Procedure
1. **Measure**: `scripts/mesh_stats.py -- --objects ... --budget mobile|roblox|web|vr|console|pc`. It returns tris, estimated draw calls, materials, texture VRAM, bones, and the over-budget items.
2. **Clean**: `make_lods.py --cleanup` (merge by distance 0.1 mm, dissolve degenerate, delete loose). Remove hidden faces: back-to-back faces and faces under other parts (`qa_check` → `back_to_back`, plus manual xray).
3. **Reduce in this order** (cheapest visual loss first): hidden/interior geometry → unnecessary edge loops on flat areas (Limited Dissolve 1–5°) → over-segmented cylinders → Decimate → bake detail to normals (`blender-texture-baking`).
4. **Materials**: merge to 1–2 per asset (atlas / trim sheet / shared tiling material). Each material slot per mesh is roughly one draw call.
5. **LODs**: `scripts/make_lods.py -- --objects SM_X --rename` creates `_LOD1.._LOD3` at 50/25/12.5%. Check every LOD silhouette with `look`/`review_shots`.
6. **Re-measure**, then QA, then export (`blender-export-pipelines`).

## Budgets (guidance per asset, 2026)
| Platform | Hero char tris | Prop tris | Mats/asset | Max texture | Bones |
|---|---|---|---|---|---|
| Mobile | 5–15k | 0.3–3k | 1–2 | 1024 | ≤75 |
| Roblox | body ≤10,742 (head 4k, torso 1.75k, limb 1,248); accessory/clothing 4k | ≤20k per MeshPart | 1 (SurfaceAppearance) | 1024 (PBR), 4k max | R15 + optional |
| Web (three.js/Babylon) | 10–30k | 1–10k | 1–2 | 2048 | ≤100 |
| Standalone VR (Quest) | 10–40k | 1–10k | 1–3 | 2048 | ≤100 |
| Console / PC | 50–150k | 5–50k | 2–6 | 4096 | 150–300 |
| UE5 Nanite (static) | — | millions OK | few | 4096+ | n/a |
Whole-scene limits matter more than single assets: mobile ≈ 100–300k tris visible and < 100–200 draw calls; PC ≈ millions of tris and < 2–5k draw calls.

## Decimate modes
| Mode | Use | Notes |
|---|---|---|
| `COLLAPSE` (ratio) | organic, scans, LODs | `use_symmetry`, vertex group factor to protect faces/hands; triangulates |
| `UNSUBDIV` (iterations) | meshes made by subdividing quads | restores the quad grid cleanly |
| `DISSOLVE` (planar, angle) | hard-surface / CAD | delimit `{"SEAM","SHARP","MATERIAL","UV"}`; keeps the silhouette, makes n-gons → triangulate on export |
Protect UV seams and silhouette: decimate a copy, then compare. If UVs tear at LOD1, the ratio is too aggressive for that topology, so re-unwrap or use a manual LOD.

## The hidden cost: vertex splits
GPU vertex count = unique (position, normal, UV, color) combinations. Every UV seam and hard edge **duplicates** vertices, so engine vertex counts are often 1.5–3× Blender's. Minimize seams where they aren't needed, keep hard edges = seams (so the split happens once), and don't add vertex colors or extra UV sets you don't use.

## LOD rules
- Halve the tris per level. Switch at screen size ~0.5 / 0.25 / 0.125 (UE "Screen Size", Unity LOD Group %, Godot `lod_bias` auto).
- LODs keep the same materials (or fewer: merge them at LOD2+), same pivot, same bounds.
- Skeletal LODs: remove finger/face bones at LOD2+ (the engine bone-reduction tools handle this). Keep the skinning on the same skeleton.
- Far LOD / foliage: impostor/billboard. Unreal Nanite (static, opaque/masked) and Godot's auto mesh LOD can replace a hand-made chain.
- Roblox: no manual LODs. `RenderFidelity=Automatic` does it. Keep each MeshPart ≤ 20k tris and use a simple `CollisionFidelity` (Box/Hull) for non-walkable parts.

## Draw calls and batching
- **Merge** static meshes that share a material and are always seen together (join objects). **Don't merge** across large areas, because that defeats frustum/occlusion culling.
- **Instancing**: repeated objects as linked duplicates (Alt+D, shared mesh) or collection instances. They export as instances (glTF `EXT_mesh_gpu_instancing` with `export_gpu_instances`) or as one mesh + transforms in the engine.
- **Atlases/trim sheets**: put many props on one texture set. Trim sheets let walls, panels and pipes share one 2k material.
- **Texture memory** (upper bound, uncompressed RGBA8 + mips): 1k = 5.3 MB, 2k = 21 MB, 4k = 85 MB. Engines compress (BC7/ASTC ≈ 4–8×). Pack grayscale maps into ORM channels to cut it 3×.

## Collision
Keep collision separate and simple: boxes/convex hulls of ≤ 32–255 verts. UE `UCX_<Mesh>_##`, Godot `-colonly`/`-convcolonly` suffix, Unity MeshCollider on a simplified mesh, Roblox `CollisionFidelity`. Never use the render mesh as a physics mesh for anything that moves.

## Rig and animation cost
Limit to 4 influences per vertex (`vertex_group_limit_total(limit=4)` + normalize). Remove non-deforming bones from the export (`use_armature_deform_only`). Bake constraints and drivers to keys. Shape keys cost memory per vertex, so drop unused ones and keep only deltas (glTF sparse accessors handle this).

## Gotchas
- Decimate on meshes with unapplied modifiers: `make_lods.py` evaluates them first. Other paths need you to apply them.
- Join (`Ctrl+J`) merges materials and UV maps by **name**. Rename the UV maps identically first, or the UVs get lost.
- The `Weld` modifier is the non-destructive merge by distance. Use `mode="CONNECTED"` to avoid welding separate parts.
- Triangulate before measuring if the engine will. Quads already count as 2 tris in the stats.




# blender-geometry-nodes

> Source file: `sources/blender/blender-skills/skills/blender-geometry-nodes/SKILL.md`


---
name: blender-geometry-nodes
description: Geometry Nodes in Blender 5.3 - fields, domains, attributes, instancing, zones (simulation/repeat/for-each), closures/bundles, lists, SDF grids, node tools, baking, plus a JSON-to-node-tree builder and socket inspector. Use for scattering, procedural assets/environments, parametric tools and modifier inputs.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Geometry Nodes

The execution model is in `blender-core`. Build trees with `scripts/gn_builder.py`, a compact JSON spec that's far cheaper than raw bpy. Look up exact socket names first, because they change between versions:
```
scripts/gn_builder.py -- --describe GeometryNodeDistributePointsOnFaces GeometryNodeInstanceOnPoints
scripts/gn_builder.py -- --spec scatter.json --apply Ground --set Density=20 Seed=3 Mask=@paint_mask
```
`--set Name=@attr` feeds a modifier input from a named attribute. The result reports evaluated vert/face counts and node warnings. The spec format is in the script docstring; full examples are in [references/recipes.md](references/recipes.md).

## Core concepts (get these right or nothing works)
- **Geometry** flows left→right through sockets with **circle** shapes. **Fields** (diamond sockets) are functions evaluated per element **on the node that consumes them**, in that node's domain/context.
- **Domains**: Point, Edge, Face, Face Corner, Spline, Instance, Layer. `Capture Attribute` freezes a field at a point in the graph (before topology changes), and `Evaluate on Domain` converts between domains.
- **Attributes**: built-ins (`position`, `normal`, `sharp_face`, `material_index`, `UVMap`...) plus named ones via `Store Named Attribute`. Named attributes persist after the modifier. That's how GN data reaches shaders (Attribute node) and exporters (glTF `export_attributes`, which exports names starting with `_`).
- **Instances** are cheap (one mesh, many transforms). **Realize Instances** only when you must edit per-instance geometry or export a single mesh. Realize as late as possible.
- Inputs exposed on the group interface become **modifier inputs** (5.2: `mod.properties.inputs.<identifier>.value`). Panels group them, menu sockets give enums.

## Zones and advanced types
| Feature | Nodes | Use |
|---|---|---|
| Simulation zone | `GeometryNodeSimulationInput/Output` (paired) | per-frame state: growth, particles, erosion; bake to keep |
| Repeat zone | `GeometryNodeRepeatInput/Output` | iterate N times (L-systems, relaxation, recursive subdivision) |
| For Each Element | `GeometryNodeForeachGeometryElementInput/Output` | run a sub-graph per element (per building lot, per island) |
| Closures / Bundles (5.0+) | `NodeClosureInput/Output`, `NodeCombineBundle`/`NodeSeparateBundle`, Evaluate Closure | pass functions/structured data around; reusable "strategy" node groups |
| Lists (5.2) | `GeometryNodeFieldToList`, `ListGetItem`, `ListLength`, `SortList`, `FilterList` | real arrays, not fields |
| Grids/SDF (4.x–5.x) | `MeshToSDFGrid`, `SDFGridBoolean`, `SDFGridFillet`, `SDFGridOffset`, `GridToMesh` | smooth booleans, remeshing, fillets, voxel effects |
| Grids/lists/curves (5.3) | `GridSolvePoisson`, `RasterizePoints`, `GridTopologyBoolean`, `GridDeactivateVoxels`, `GetGridNames`, `CombineList`, `ConstructCurves`, `GeometryMaterials`, `FunctionNodeGetVectorComponent` | fluid-like/voxel effects, fixed small lists, curves from position lists |
| Physics (5.2, experimental) | `GeometryNodeXPBDSolver` + bundles | node-based cloth/hair, see `blender-simulation` |
| Gizmos | `GizmoLinear/Dial/Transform` | viewport handles for inputs |
Zones need `input.pair_with_output(output)` (spec key `pairs`), plus items on the output node (`repeat_items`, `state_items`, ...; spec 4th node field).

## Procedure
1. Sketch the data flow: source geometry → selection/masks (fields) → generate/instance → transform/randomize → realize/merge → set materials/shading → output.
2. `--describe` every node type you'll use, then write the spec and build. Check `node_warnings` and the evaluated counts.
3. Expose only meaningful inputs (density, seed, scale range, materials), with min/max set.
4. Look at it (`look`), check `blender-asset-qa` if the result will be exported (realized geometry), and check `blender-game-optimization` for instance counts and tris.
5. Ship: either keep it procedural (the .blend/asset library), or apply the modifier / `visual_geometry_to_objects` for exporters.

## Rules
- Randomness: always expose a `Seed`, and use `Random Value` with the ID/Index field so results stay stable when counts change.
- Scale-independent setups use `Object Info` (Relative) and real units. Apply the object scale or read it explicitly.
- Materials: `Set Material` inside the tree. The material must exist in the file, and instances keep their own materials.
- Shading: GN output loses auto-smooth unless you add `Set Shade Smooth` + (5.x) the `Smooth by Angle` essentials group, or store `sharp_edge`.
- UVs: primitives output `UVMap` via their UV output. Store it with `Store Named Attribute` (Face Corner, 2D Vector, name `UVMap`) or it's dropped.
- Performance: avoid realizing millions of instances, prefer Points + instances for scatter, use `Merge by Distance` sparingly, and simulation zones need baking for playback/export (`object.geometry_node_bake_single` or modifier `bakes`).
- Node tools (`ng.is_tool = True`, `is_mode_edit` etc.) turn a group into an operator in the 3D View menus, for editing workflows.

## Gotchas
- 5.2: `mod["Socket_2"]` no longer works. Use `getattr(mod.properties.inputs, ident).value`, and `.type = "ATTRIBUTE"` + `.attribute_name` for attribute inputs. Compare and Random Value **sockets changed**: Random Value now has single dynamic `Min`/`Max`/`Value` sockets typed by `data_type`. Link by name, and `--describe` when unsure.
- 5.3: Import PLY's output is `Geometry` (was `Mesh`) and is a point cloud for Gaussian-splat files. Curve to Mesh adds `Miter Scale`; Realize Instances adds `Preserve Normals` (negative-scale instances).
- Sockets that are disabled for the current mode/data type are still in `node.inputs` with the same name. The builder picks the **enabled** one. Set `data_type`/`mode` props first (the builder sets props before links).
- `nt.interface.new_socket(...)` is the 4.0+ API (`ng.inputs.new` is gone).
- Exporters see the **evaluated** mesh. Instances become glTF instancing (`export_gpu_instances`) or are realized on export.




# blender-geometry-nodes — reference: recipes.md

> Source file: `sources/blender/blender-skills/skills/blender-geometry-nodes/references/recipes.md`


# gn_builder recipes (specs verified on 5.2)

Pass these as `spec=` (MCP) or save them as JSON for `--spec`. Run `--describe` to check socket names when you change node types.

## Scatter instances on a surface
```json
{"name": "GN_Scatter",
 "inputs": [["Geometry","GEOMETRY"], ["Density","FLOAT",10,{"min":0}], ["Seed","INT",0],
            ["Instance","OBJECT"], ["Scale Min","FLOAT",0.8], ["Scale Max","FLOAT",1.2]],
 "outputs": [["Geometry","GEOMETRY"]],
 "nodes": {
   "dist": ["GeometryNodeDistributePointsOnFaces", {"distribute_method":"RANDOM"}],
   "obj":  ["GeometryNodeObjectInfo", {"transform_space":"RELATIVE"}],
   "rnd":  ["FunctionNodeRandomValue", {"data_type":"FLOAT"}],
   "inst": ["GeometryNodeInstanceOnPoints"],
   "join": ["GeometryNodeJoinGeometry"]},
 "links": [["in.Geometry","dist.Mesh"], ["in.Density","dist.Density"], ["in.Seed","dist.Seed"],
           ["in.Instance","obj.Object"], ["dist.Points","inst.Points"], ["obj.Geometry","inst.Instance"],
           ["dist.Rotation","inst.Rotation"],
           ["in.Scale Min","rnd.Min"], ["in.Scale Max","rnd.Max"], ["in.Seed","rnd.Seed"], ["rnd.Value","inst.Scale"],
           ["inst.Instances","join.Geometry"], ["in.Geometry","join.Geometry"], ["join.Geometry","out.Geometry"]]}
```
5.2: Random Value has dynamic sockets (`Min`, `Max`, `ID`, `Seed` → `Value`) whose type follows `data_type`. Older tutorials use index-based duplicates, which no longer exist. Distribute Points outputs `Rotation` (aligned to the normal) directly.

## Pipe / cable along a curve
```json
{"name": "GN_Pipe",
 "inputs": [["Geometry","GEOMETRY"], ["Radius","FLOAT",0.05], ["Resolution","INT",12]],
 "outputs": [["Geometry","GEOMETRY"]],
 "nodes": {"circle": ["GeometryNodeCurvePrimitiveCircle"],
           "c2m": ["GeometryNodeCurveToMesh", {}, {"Fill Caps": true}],
           "smooth": ["GeometryNodeSetShadeSmooth"]},
 "links": [["in.Resolution","circle.Resolution"], ["in.Radius","circle.Radius"],
           ["in.Geometry","c2m.Curve"], ["circle.Curve","c2m.Profile Curve"],
           ["c2m.Mesh","smooth.Geometry"], ["smooth.Geometry","out.Geometry"]]}
```
Apply to a curve object (`bpy.data.curves.new(..., "CURVE")`). Add `Resample Curve` for even segments.

## Repeat zone (iterative subdivide)
```json
{"name": "GN_Repeat", "inputs": [["Geometry","GEOMETRY"], ["Count","INT",3]], "outputs": [["Geometry","GEOMETRY"]],
 "nodes": {"rin": ["GeometryNodeRepeatInput"], "rout": ["GeometryNodeRepeatOutput"],
           "sub": ["GeometryNodeSubdivideMesh", {}, {"Level": 1}]},
 "pairs": [["rin","rout"]],
 "links": [["in.Count","rin.Iterations"], ["in.Geometry","rin.Geometry"], ["rin.Geometry","sub.Mesh"],
           ["sub.Mesh","rout.Geometry"], ["rout.Geometry","out.Geometry"]]}
```
The repeat output starts with one `Geometry` item. Add more state with the 4th node field: `{"repeat_items": [["GEOMETRY","Geometry"], ["FLOAT","Value"]]}`.

## Store a mask attribute for shaders/export
```json
{"name": "GN_HeightMask", "inputs": [["Geometry","GEOMETRY"]], "outputs": [["Geometry","GEOMETRY"]],
 "nodes": {"pos": ["GeometryNodeInputPosition"], "sep": ["ShaderNodeSeparateXYZ"],
           "store": ["GeometryNodeStoreNamedAttribute", {"data_type":"FLOAT","domain":"POINT"}, {"Name":"_height"}]},
 "links": [["in.Geometry","store.Geometry"], ["pos.Position","sep.Vector"], ["sep.Z","store.Value"],
           ["store.Geometry","out.Geometry"]]}
```
Read it in a material with an Attribute node (`attribute_name="_height"`). glTF exports `_`-prefixed attributes with `export_attributes=True`.

## Shader tree with the same builder
```json
{"tree": "shader", "material": "M_Rust",
 "nodes": {"out": ["ShaderNodeOutputMaterial"], "bsdf": ["ShaderNodeBsdfPrincipled"],
           "noise": ["ShaderNodeTexNoise", {}, {"Scale": 8.0}], "ramp": ["ShaderNodeValToRGB"]},
 "links": [["noise.Fac","ramp.Fac"], ["ramp.Color","bsdf.Base Color"], ["bsdf.BSDF","out.Surface"]]}
```




# blender-hair-grooming

> Source file: `sources/blender/blender-skills/skills/blender-hair-grooming/SKILL.md`


---
name: blender-hair-grooming
description: Hair and fur in Blender 5.3 - hair curves on a surface, guides + interpolated children with the bundled hair node assets (clump, curl, noise, droop), density masks, Principled Hair BSDF (melanin), Curves Sculpt combing, 5.2 node Hair Dynamics, game hair cards with a rendered strand atlas, Alembic/USD groom export. Use for hair, fur, beards, eyebrows, grass tufts.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Hair grooming

The execution model is in `blender-core`. Hair physics details are in `blender-simulation`, and look-dev in `blender-lighting-lookdev`.

## One call each
```
scripts/groom.py -- --surface Head --mask Scalp --length 0.15 --children 150000 --clump 0.5
scripts/groom.py -- --surface Head --mask Beard --length 0.02 --droop 0.2 --curl 0.004 --melanin 0.9 --name Beard
scripts/groom.py -- --surface Body --length 0.025 --droop 0.3 --clump 0.3 --name Fur
scripts/groom.py -- --cards Hair --card-count 150 --atlas-res 2048 --out //textures      # game hair cards
```

## How pros groom
1. **Surface first**: the scalp is a mesh (or the head itself) with **UVs** (hair attaches by UV) and a **vertex group** painted where hair grows. That group becomes the density mask, so soft edges give a natural hairline.
2. **Guides → children**: a few hundred to a few thousand guides carry the shape, and thousands of interpolated children give the volume. Style the guides, never the children.
3. **Shape in layers**: length, then clump (strands gather into locks), then curl/wave, then frizz/noise, then profile (thin tips). Keep each a separate modifier you can toggle.
4. **Comb by hand** for anything hero: Curves Sculpt mode brushes (`Comb`, `Add`, `Puff`, `Pinch`, `Grow/Shrink`, `Smooth`, `Slide`, `Density`, `Delete`, `Pull Tips`). Procedural droop gives a believable base, not a hairstyle.
5. Look-dev under the final lights. Hair reads mostly from **specular** and depth (clumps catch highlights), not albedo.

## groom.py
- Runs 5.2's Add Empty Hair (`object.curves_empty_hair_add`). It parents to the surface, sets `surface`/`surface_uv_map`, adds **Capture Rest Geometry** to the surface, and adds the node **Hair Dynamics** modifier (pinned last, experimental). Then it stacks the bundled assets: Generate (`--density` guides/m²) → Interpolate (`--children`/m², `--viewport` fraction in the viewport) → Clump → Curl → Displace + Shrinkwrap (`--droop` × length down, kept 2 mm above the surface) → Noise → Set Hair Curve Profile (`--radius`, tip taper).
- **Clump/curl guide distance = 10% of `--length`.** The asset's default 0.1 m collapses a whole head into a few tufts.
- Each asset stays a modifier with live inputs, so tweak there. Inputs by name: `getattr(md.properties.inputs, identifier).value`; vertex-group masks use `.type = "ATTRIBUTE"`, `.attribute_name`.
- It reports curves, mean length, the max root gap to the surface (must be ~0) and the modifier stacks. Evaluated counts in background mode use the viewport amount.

## Numbers
| | Value |
|---|---|
| Human scalp | ~100–150k hairs, ~200/cm². CG: 30k–150k rendered strands, 300–3000 guides |
| Strand radius | real 0.03–0.05 mm. Use 0.05 mm (`--radius 0.00005`), thicker with fewer strands |
| Melanin (Principled Hair, Chiang) | black 1.0 · dark brown 0.8 · brown 0.65 · light brown 0.45 · blond 0.25 · platinum 0.1. Red: 0.5 + redness 0.9. Grey: 0 + tint |
| Roughness | 0.25–0.35 (glossy) … 0.5 (dry). Radial roughness 0.3 |
| Fur | length 1–5 cm, density 200k–2M/m², little clump |
`HUANG` (4.0+) models elliptical cross-sections and is better for close-ups. `CHIANG` is the reference default.

## Game hair cards (`--cards HAIR`)
- Picks `--card-count` well-spread strands (farthest-point sampling) of the evaluated groom and builds a ribbon along each: `--card-width` m, tapering to 30% at the tip, lying flat on the surface (side = tangent × surface normal). UV v runs root 0 → tip 1, one atlas column per card (`--atlas-columns`).
- Renders the atlas with Cycles from flat strand clumps: `T_<name>_BC` (darker roots, coverage in alpha, Standard view), plus `T_<name>_RootTip` and `T_<name>_ID` (Raw, linear data). The card material uses Dithered alpha with no backface culling.
- Pros layer cards from the scalp outward: dense, wide, opaque cards on the scalp to hide skin; mid layers; then thin flyaway cards on top. Budgets: hero 20k–60k tris, NPC 5k–15k. Bend cards in S/C shapes, never flat planes, and check from every angle. Engines use alpha test/dither + depth prepass, root-tip for darkening/AO and ID for per-strand variation. Add a tangent (flow) map along V for anisotropic specular.

## Export grooms
Strand hair for UE Groom/Houdini: Alembic (`wm.alembic_export`) or USD (`wm.usd_export(export_curves=True)`). Both write the evaluated curves (measured: 246/246 curves round-trip). Bake the modifier stack first if the target needs guides only.

## Gotchas
- No UVs on the surface means `Generate` has nothing to attach to. Add UVs before grooming.
- Changing the surface topology after grooming breaks attachment. Groom last, or re-run.
- Scale: apply the head's scale. Lengths and densities are world meters.
- Viewport: keep `--viewport` ≤ 0.2 on full heads. Final strand counts only appear in renders.
- Hair Dynamics simulates on playback. For stills on frame 1 it's a pass-through. Bake it (`blender-simulation`) before animated renders.




# blender-hardsurface-modeling

> Source file: `sources/blender/blender-skills/skills/blender-hardsurface-modeling/SKILL.md`


---
name: blender-hardsurface-modeling
description: Hard-surface and prop modeling in Blender 5.3 - blockout-to-detail flow, non-destructive modifier stacks (Mirror, Boolean Exact/Manifold, Bevel, Weighted Normal, Smooth by Angle), mid-poly vs subdivision vs high-to-low workflows, shading/custom normals, cylinder segment budgets, edge attributes from Python. Use for weapons, vehicles, props, architecture, mechanical parts.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Hard-Surface Modeling

The execution model is in `blender-core`. Run `blender-asset-qa` after every modeling pass.

## Pick the workflow first
| Workflow | When | Output |
|---|---|---|
| **Mid-poly** (bevel + weighted normals, no bake) | modern games, props seen up close, fast iteration | game mesh directly; tiling materials/trim sheets |
| **High → low** (high via booleans+bevel or subd, low baked) | hero assets, unique textures, tight tri budgets | `_high` + `_low` → `blender-texture-baking` |
| **Subdivision** (support loops/creases + Subsurf) | renders, product viz, film | smooth surfaces, edges held by loops/creases |

## Procedure
1. **Blockout** at real scale (`ob.dimensions`) from primitives. Settle the silhouette and proportions before any detail. Check against references.
2. **Apply scale** (`transform_apply(scale=True)`) before bevels, booleans or solidify, because modifier distances use object space.
3. **Primary → secondary → tertiary** forms. Booleans for cuts and panels, then bevels. Small tertiary details go in normal maps/decals, or into the high-poly as "floaters" for baking.
4. **UV the base mesh now** (mid-poly). Bevel/Boolean modifiers propagate UVs, but after bevels no edge is sharp enough to auto-seam. Then **build the stack** with `scripts/apply_stack.py -- --objects Body --preset midpoly --cutters Cut1 Cut2`. Order: Mirror → Booleans → Bevel → Weighted Normal → (Triangulate at export).
5. **Shading check**: smooth shading + Weighted Normal (keep sharp). There must be no gradients across flat faces. View with a matcap or `look` in `solid` shading.
6. **QA** with `blender-asset-qa`, then apply the stack only on an export copy (`--apply`), keeping the editable source.

## Stack rules
- **Booleans**: put cutters in a `Cutters` collection with display `WIRE` and `hide_render=True`. Solver: `EXACT` (robust default), `MANIFOLD` (much faster, but inputs must be closed manifold), `FLOAT` (legacy fast, fragile with coplanar faces). With many cutters, use `operand_type="COLLECTION"`.
- Avoid coplanar boolean faces: extend cutters slightly past the surface. They also cause z-fighting.
- **Bevel**: `limit_method="ANGLE"` (30°), or `"WEIGHT"` with a `bevel_weight_edge` attribute for hand-picked edges. Turn on `use_clamp_overlap`, `harden_normals=True`, `miter_outer="MITER_ARC"`. Width ≈ 0.5–2% of the part's size, kept consistent across the asset.
- **Weighted Normal** after Bevel: `mode="FACE_AREA"`, `keep_sharp=True`, weight 50. Needs smooth faces (remove the `sharp_face` attribute or call `shade_smooth`).
- **Smooth by Angle** (4.1+, replaces auto smooth): `bpy.ops.object.shade_auto_smooth(angle=rad)` adds a GN modifier, or `shade_smooth_by_angle` sets `sharp_edge` destructively.
- **Mirror**: `use_clip=True`, `use_mirror_merge=True`. Model one half only at x ≥ 0.
- **Subdivision**: hold edges with support loops (a loop 1–5% of the face width from the edge) or `crease_edge` (0–1). Turn on `use_limit_surface`. Don't use creases if the asset goes to an engine.
- **Triangulate** only for export/baking (`keep_custom_normals=True`, `BEAUTY`). Triangulating the bake mesh and the export mesh identically keeps normal maps synced.

## Topology rules
- **N-gons**: fine on flat, non-deforming faces in mid-poly/game meshes. Never use them on curved surfaces or anything that subdivides or deforms.
- **Poles** (5+ edges) should sit on flat areas, never on a curvature peak or bevel.
- **Cylinder segments by on-screen size**: small (bolts) 6–8, medium (handles) 12–16, large (barrels) 24–32, hero/close-up 48+. Use multiples of 4 or 8 so booleans/mirrors line up with existing loops.
- **No long, thin triangles** across visible curved areas (shading and LOD artifacts).
- **Panel lines**: inset + extrude in (mid-poly) or a boolean groove on the high-poly, then bake.
- Spend density where the silhouette needs it, not on flat faces.

## Edge/face attributes from Python (4.0+ names)
```python
me = ob.data
bw = me.attributes.get("bevel_weight_edge") or me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
cr = me.attributes.get("crease_edge") or me.attributes.new("crease_edge", "FLOAT", "EDGE")
sh = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
bw.data[edge_index].value = 1.0; sh.data[edge_index].value = True
me.edges[edge_index].use_seam = True          # seams are still an edge property
```
Select sharp edges by angle in bmesh: `e.calc_face_angle(0) > math.radians(30)`.

## Gotchas
- A bevel that looks blobby or flips usually means unapplied/non-uniform scale or overlapping geometry (turn on clamp).
- A Boolean that returns nothing or garbage: the cutter isn't closed/manifold (Exact copes, Manifold fails), or its normals are inverted.
- Weighted Normal has no effect: faces are flat-shaded, or an earlier modifier destroyed the custom normals.
- 5.2: the GN `Mesh Bevel` node exists for procedural bevels inside node trees (`blender-geometry-nodes`).
- 5.3: LoopTools is built in (`mesh.relax_edge_loops`, `curve_edge_loops_between_selected`, `fit_edge_loops_to_annotation`, `space_edge_loops_evenly`). `mesh.primitive_quad_sphere_add(segments=4)` gives an all-quad cube-sphere: no pinched poles, so it subdivides and bevels cleanly.
- Trim-sheet/mid-poly assets: UVs go to the trim strips (`blender-retopology-uv`) and materials tile (`blender-pbr-materials`).




# blender-lighting-lookdev

> Source file: `sources/blender/blender-skills/skills/blender-lighting-lookdev/SKILL.md`


---
name: blender-lighting-lookdev
description: Lighting, cameras and look-dev in Blender 5.3 - studio 3-point and product lighting, HDRI environments, sun/sky exteriors, interiors, light linking, physically based light units, camera focal lengths/composition/DOF, cyclorama backdrops, looping turntables for asset presentation. Use when presenting assets, setting up scenes for rendering, or judging materials under consistent light.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Lighting & Look-dev

The execution model is in `blender-core`. Render settings are in `blender-rendering`. Full time-of-day, night and fog environments are in `blender-time-of-day`.

## One call: presentation scene
```
scripts/turntable.py -- --objects Hero --rig studio --backdrop --frames 120 --lens 85
scripts/turntable.py -- --objects Hero --rig both --hdri //hdri/studio_small_09_2k.exr --hdri-strength 0.8
```
This builds a camera framed to the bounding sphere (on the narrower frame axis), a key/fill/rim area-light rig scaled to the asset, an optional 18%-grey cyclorama, and a pivot that orbits camera + lights + backdrop in a seamless loop. **The asset itself isn't modified.** Everything lives in the `LD_Lookdev` collection, and re-running replaces it. Set the render resolution **before** running, because framing depends on the aspect ratio.

## Lighting recipes
| Situation | Setup |
|---|---|
| Asset / product review | 3-point: key 45° side, 30–40° up; fill opposite at ⅓ power and lower; rim behind for silhouette. Large soft area lights (size ≈ object), neutral grey backdrop, Khronos PBR Neutral view |
| Reflective product (metal, glass, car paint) | large softboxes/strip lights *reflected* in the surface, plus a black/white gradient environment. Shape the reflections, not the illumination |
| Exterior day | Sun light (angle 0.5° for sharp, 2–5° for softer) + sky (`ShaderNodeTexSky`, `sky_type` `MULTIPLE_SCATTERING`/`SINGLE_SCATTERING`; 5.x replaced "Nishita"; `PREETHAM`/`HOSEK_WILKIE` legacy) with `sun_elevation`/`sun_rotation` matching the Sun light (5.3: `sun_disc` now emits light, so turn it off when a Sun lamp is the sun), or an HDRI of the matching time of day |
| Interior | HDRI/sky through the windows + portal area lights in the openings, bounces ≥ 4, then practical lights (lamps) at real wattage |
| Character / portrait | soft key from above-front, a reflector-like fill, rim or hair light, an eye catchlight. 85–135 mm lens |
| Stylized / game screenshot | match the engine: one directional + ambient/HDRI, no fancy GI, so it looks like it will in-game |
- **HDRI**: Poly Haven (CC0) via the blender-mcp `search_assets`/`import_asset`, or `ShaderNodeTexEnvironment` + Mapping (Z rotation aligns the sun). Strength 0.5–1.5. Clamp sun hotspots if they cause fireflies.
- **Light linking** (4.0+, Cycles + EEVEE): set `light_obj.light_linking.receiver_collection` / `blocker_collection` (on the light **object**) to light only what you choose, like a hero rim that doesn't touch the backdrop. Portals: `light.cycles.is_portal = True` on area lights in window openings.
- **Units**: point/spot/area in Watts (a 60 W bulb ≈ point light 40–60 W in Blender), sun in W/m² (irradiance; 1000 ≈ physical midday, but use 3–10 with AgX for natural results), emission strength ≈ W/m². Keep lights physically plausible and control the overall image with exposure.
- **Shadows**: light size controls softness. A bigger, closer light is softer. Contact shadows should exist where objects touch, so check that nothing floats (`blender-asset-qa` `ground_z`).

## Camera rules
- Focal length: 24–35 mm environments/interiors (keep verticals straight: camera level, or shift instead of tilting), 50 mm natural, **85–135 mm products and portraits** (no distortion), 200 mm+ compressed telephoto.
- Composition: rule of thirds / centered symmetric for products, horizon off-center, leading lines, headroom. Show the silhouette (3/4 view at slight elevation 10–25°).
- DOF (`cam.data.dof.use_dof`, `focus_object`, `aperture_fstop`): f/2.8–5.6 for products at real scale. DOF depends on scale, so a wrong scene scale ruins it.
- Clip start/end tight around the subject (the script does this), which avoids precision artifacts.
- Sensor fit AUTO uses the larger axis. Portrait renders need framing on the width.

## Look-dev procedure (material approval)
1. Neutral setup: `--rig studio` or a neutral HDRI, grey backdrop, Khronos PBR Neutral or AgX (pick one and keep it).
2. Add a calibration chart object if needed (a grey 18% sphere, a chrome sphere, a Macbeth chart) next to the asset.
3. Turntable at 24–30 fps, 120–240 frames, 85 mm. Render previews with `render_batch.py --preset preview --format MP4`.
4. Check the materials under 2–3 different HDRIs. A good PBR material holds up in all of them (`blender-pbr-materials` sanity checks).

## Gotchas
- World lighting is invisible if `world.node_tree` has no Background → World Output link (the script ensures one).
- EEVEE needs `use_raytracing` for good reflections. Light probes (Volume/Sphere/Plane) still help static GI in interiors.
- Area lights that are too small and bright make fireflies in Cycles. Increase the size, decrease the power.
- A turntable that rotates the **asset** changes its transforms and animation data, which is why this rig orbits the camera instead.




# blender-pbr-materials

> Source file: `sources/blender/blender-skills/skills/blender-pbr-materials/SKILL.md`


---
name: blender-pbr-materials
description: Physically based materials in Blender 5.3 - metal/roughness rules, Principled BSDF inputs, color spaces (sRGB vs Non-Color), measured albedo/F0 values, texture-set auto-wiring, ORM channel packing, DirectX vs OpenGL normals, alpha modes, displacement, view transforms (AgX, Khronos PBR Neutral), engine-ready material rules. Use when creating, fixing, or exporting materials and textures.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# PBR Materials

The execution model is in `blender-core`. Measured values are in [references/pbr-values.md](references/pbr-values.md).

## Fast paths
- Texture set → material: `scripts/build_pbr_material.py -- --name M_Crate --textures //tex/crate --objects SM_Crate`. It detects maps by filename (Poly Haven, ambientCG, Substance, UE suffixes), sets color spaces, splits ORM, flips DirectX normals, and routes AO to glTF.
- Solid physically-plausible material: `--preset gold|iron|plastic|rubber|wood|glass|skin|...` with an optional `--color R G B` (sRGB).

## The rules (violations are what make renders look "CG")
1. **Metallic is binary**: 0 (dielectric) or 1 (raw metal). Use in-between values only on transition pixels (dust or rust edges on metal). Painted metal counts as dielectric.
2. **Base color = albedo with no lighting**: no baked shadows/AO/highlights. Dielectric range is sRGB ~30–240 (linear 0.012–0.87): charcoal ≈ 50, fresh snow ≈ 240. Metals: base color = F0 reflectance, sRGB 180–255, never dark.
3. **Roughness carries the realism**. Break it up with grunge, smudges and wear. A constant roughness value looks fake; vary it ±0.1–0.2 across a surface.
4. **Color spaces**: Base Color and Emission use `sRGB`. Roughness, Metallic, Normal, AO, Height, Opacity and ORM use `Non-Color`. A wrong color space is the #1 bug (washed-out normals, wrong roughness).
5. **Specular**: leave `IOR` 1.5 and `Specular IOR Level` 0.5 for almost all dielectrics. Change IOR only for known materials (water 1.33, glass 1.5, diamond 2.42).
6. **Normal maps**: Blender, glTF, Unity and Roblox use **OpenGL** (Y+). Unreal and Substance's DirectX preset use **DirectX** (Y-), so flip G when converting. The bake and the target must use the same tangent basis (MikkTSpace) and the same triangulation.
7. **AO**: the Principled BSDF has no AO input. For engines, ship AO in the ORM red channel. For Cycles renders, don't multiply AO into base color, because the renderer computes occlusion.

## Principled BSDF (5.2) quick map
`Base Color`, `Metallic`, `Roughness`, `IOR`, `Alpha`, `Normal`, `Thin Wall` (5.2: leaves/paper/fabric sheets without volume), `Subsurface Weight/Radius/Scale` (skin, wax; Scale in meters ≈ 0.005–0.02 for skin), `Specular IOR Level`, `Specular Tint`, `Anisotropic`, `Transmission Weight` (glass/liquids), `Coat Weight/Roughness/Normal` (car paint, varnish), `Sheen Weight` (cloth, velvet), `Emission Color/Strength` (strength in W/m²-ish units; 1–10 for screens, 50+ for bulbs), `Thin Film Thickness/IOR` (soap, oil, coated lenses), `Diffuse Roughness`, `Transmission Dispersion Scale/Abbe Number` (5.3: gems, prisms; Abbe ≈ 64 crown glass, 55 diamond, 30–40 flint glass; lower = more color fringing). 5.3 transmission also follows `Anisotropic`.

## Engine export rules
| Target | Maps | Packing | Normal |
|---|---|---|---|
| glTF / web / Godot | baseColor(+alpha), metallicRoughness, normal, occlusion, emissive | glTF: **R=AO G=Rough B=Metal** (ORM) | OpenGL |
| Unreal | BaseColor, Normal, ORM | R=AO G=Rough B=Metal | DirectX (UE flips on import if the texture is marked) |
| Unity URP/HDRP | BaseMap, Normal, MetallicSmoothness / HDRP MaskMap | URP: R=Metal A=**Smoothness** (1-rough). HDRP Mask: R=Metal G=AO B=DetailMask A=Smoothness | OpenGL |
| Roblox SurfaceAppearance | ColorMap(+alpha), NormalMap, MetalnessMap, RoughnessMap, EmissiveMaskContent | separate grayscale maps, no packing | OpenGL, tangent space |
- Only image-texture → BSDF chains export. Procedural nodes, Mix nodes and math become nothing in engines, so bake them first (`blender-texture-baking`).
- One material per texture set. Every extra material is an extra draw call (`blender-game-optimization`).
- Power-of-two textures (512/1024/2048/4096). Use PNG/TGA for data maps, never JPEG for normals.

## Alpha
`mat.surface_render_method = "DITHERED"` (cutout/alpha-clip, sorts correctly, good for foliage/hair cards) or `"BLENDED"` (true transparency, glass/UI). Connect `Alpha`. glTF exports CLIP/BLEND from the alpha setup. Prefer dithered/clip for games.

## Displacement
Height map → `Displacement` node → Material Output `Displacement`. `mat.displacement_method`: `BUMP` (shading only, everywhere), `BOTH`/`DISPLACEMENT` (Cycles, needs dense or adaptively subdivided geometry: Subdivision modifier `use_adaptive_subdivision`). Scale is in meters; midlevel 0.5 for 8-bit, 0 for 32-bit EXR.

## View transform (judge materials under the right one)
`scene.view_settings.view_transform`: **AgX** (default, photographic), **Khronos PBR Neutral** (what-you-see-is-the-albedo; use for asset/product review and glTF parity), **Standard** (UI/graphics/textures that must match pixels), ACES 1.3/2.0 (VFX pipelines). Never bake or author textures while looking through Filmic/AgX with an extreme "Look".

## Procedural → texture
Procedural setups (noise/voronoi wear, curvature masks via `Geometry > Pointiness` (Cycles) or `Ambient Occlusion` node, edge wear via `Bevel` node normals) are fine for renders. For engines, bake them to the texture set (`blender-texture-baking`). Node Wrangler (bundled) `Ctrl+Shift+T` does the same as `build_pbr_material.py`, but needs the UI.

## Gotchas
- `material.use_nodes` is deprecated in 5.x. New materials already have Principled + Output.
- `mat.diffuse_color` only affects the viewport (Solid mode/workbench), not renders or export.
- Images loaded headless need `image.colorspace_settings.name` set **before** baking or export.
- Shared texture images used by several materials: change the color space once, because it's per image.




# blender-pbr-materials — reference: pbr-values.md

> Source file: `sources/blender/blender-skills/skills/blender-pbr-materials/references/pbr-values.md`


# Measured PBR values

Linear values plug straight into socket `default_value`. sRGB values are for textures and color pickers.
Sources: Unreal Engine physically-based materials docs, physicallybased.info, DONTNOD charts.

## Metals (base color = F0, metallic 1)
| Metal | Linear RGB | sRGB 8-bit | Typical roughness |
|---|---|---|---|
| Silver | 0.972, 0.960, 0.915 | 252, 250, 245 | 0.1–0.3 |
| Aluminum | 0.913, 0.922, 0.924 | 245, 246, 246 | 0.2–0.5 |
| Gold | 1.000, 0.766, 0.336 | 255, 226, 155 | 0.1–0.35 |
| Copper | 0.955, 0.638, 0.538 | 250, 208, 192 | 0.2–0.45 |
| Brass | 0.910, 0.778, 0.423 | 244, 228, 173 | 0.2–0.4 |
| Iron / steel | 0.560, 0.570, 0.580 | 196, 199, 199 | 0.3–0.6 (brushed 0.25 + anisotropic) |
| Chromium | 0.550, 0.556, 0.554 | 196, 197, 196 | 0.02–0.15 |
| Titanium | 0.542, 0.497, 0.449 | 194, 187, 177 | 0.3–0.5 |
| Nickel | 0.660, 0.609, 0.526 | 211, 203, 190 | 0.2–0.4 |
| Platinum | 0.672, 0.637, 0.585 | 213, 208, 200 | 0.15–0.35 |

## Dielectrics (metallic 0, IOR 1.5 unless noted)
| Material | sRGB albedo (approx) | Roughness |
|---|---|---|
| Charcoal / black rubber | 50, 50, 50 | 0.8–0.95 |
| Asphalt (fresh / worn) | 60 / 90 | 0.8–0.95 |
| Car tire | 40 | 0.85 |
| Black plastic | 30–45 | 0.3–0.6 |
| White plastic | 220–230 | 0.2–0.5 |
| Concrete | 130–150 | 0.8–0.95 |
| Brick (red) | 150, 80, 60 | 0.8–0.9 |
| Wood (oak, unfinished) | 160, 120, 80 | 0.6–0.8; varnished 0.2 + Coat |
| Fabric (cotton) | (color) ≤ 230 | 0.8–1.0 + Sheen 0.3–0.6 |
| Leather | (color) | 0.4–0.7 |
| Skin (light / dark) | 230, 180, 160 / 90, 60, 45 | 0.4–0.6, Subsurface 1, IOR 1.4 |
| Grass | 75, 110, 45 | 0.6–0.8 |
| Sand | 190, 170, 130 | 0.8–0.95 |
| Fresh snow | 240, 240, 240 | 0.6–0.8 |
| Water | 255 + Transmission 1 | 0.0–0.05, IOR 1.33 |
| Glass | 255 + Transmission 1 | 0.0, IOR 1.5 (Thin Wall for windows: 5.2) |
| Car paint | (color) | 0.3–0.5 base, Coat 1 rough 0.03 |
| Ceramic / porcelain | 230–240 | 0.05–0.2 |

## Sanity checks for a texture set
- Average base color luminance for dielectrics: sRGB 50–200 (mean ~120). Pure black (0) or pure white (255) pixels on dielectrics are almost always wrong.
- Metal base color below sRGB 180: the metallic mask or albedo is wrong (it's probably dirt that should be dielectric).
- Roughness map near-uniform (std dev < 0.02): add variation.
- Normal map average ≈ (128, 128, 255). If the average blue is < 200 or the RGB is far off, the color space is wrong, or it's a height map labeled as normal.
- Check with `img.pixels.foreach_get(arr)` + numpy (`arr.reshape(-1,4)[:,:3].mean(0)`).




# blender-pipeline-automation

> Source file: `sources/blender/blender-skills/skills/blender-pipeline-automation/SKILL.md`


---
name: blender-pipeline-automation
description: Automate Blender 5.3 at scale - headless CLI flags, batch convert/inventory/run-any-skill-script over folders of .blend/.fbx/.glb/.obj/.usd, sharding, bpy pip module, library linking, path management, render-farm and CI patterns. Use for batch jobs, format conversion, library maintenance and pipeline tooling.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Pipeline Automation

The execution model is in `blender-core` (`run_in_blender.py` finds Blender and prints only the JSON results).

## Batch one-liners
```
blender -b -P scripts/batch_process.py -- --in "assets/**/*.fbx" --op convert --to glb --out export/
blender -b -P scripts/batch_process.py -- --in library/ --op report                      # inventory JSON lines
blender -b -P scripts/batch_process.py -- --in "src/*.blend" --op script \
    --script ../blender-asset-qa/scripts/qa_check.py --kwargs '{"profile":"game"}'       # QA a whole library
blender -b -P scripts/batch_process.py -- --in src/ --op script --script ../blender-game-optimization/scripts/make_lods.py \
    --kwargs '{"rename":true}' --save-to processed/                                      # LODs for every file
```
Each file is streamed as one JSON line with `ok`, timing and results. Failures don't stop the batch, and the summary lists them. **Parallel**: start N processes with `--shard 0/N` … `--shard N-1/N` (Blender uses one core for Python, so processes scale with CPU/GPU count).

## Headless CLI essentials
| Flag | Meaning |
|---|---|
| `-b` | background, no UI. Put it **first** |
| `file.blend` | open before running scripts. Order matters: args run left to right |
| `-P script.py` / `--python-expr "..."` | run Python |
| `--python-exit-code 1` | non-zero exit if the script raises (CI) |
| `--factory-startup` | ignore user prefs/add-ons (reproducible). Bundled add-ons still load |
| `--addons rigify,io_scene_fbx` | enable specific add-ons |
| `-E CYCLES -o //out/#### -F PNG -s 1 -e 10 -a` / `-f 5` | render (`blender-rendering`) |
| `--command extension build/validate/install-file` | extension tooling (`blender-addon-development`) |
| `-- --my args` | everything after `--` goes to the script (`sys.argv[sys.argv.index("--")+1:]`) |
| `--log "*"`, `--debug-python` | debugging. 5.0 changed the log format, so don't regex progress lines |
Environment variables: `BLENDER_USER_SCRIPTS`, `BLENDER_USER_EXTENSIONS`, `BLENDER_SYSTEM_PYTHON`. Use `OCIO` for custom color configs.

## bpy as a Python module
`pip install bpy==5.3.*` (or `5.2.*` for the LTS) (Python 3.13, matching the Blender release) gives `import bpy` in plain Python, which is handy for pytest/CI/web services. It has no UI and no GPU module by default, and it's large (~300 MB). Version-lock it with the Blender you target. The `bpy` wheel and the CLI behave the same for data API work.

## Library patterns
- **Append/link**: `bpy.data.libraries.load(path, link=...)` (see `blender-core/references/bpy-patterns.md`). 5.2: `data_from.libraries` exposes nested library paths when loading.
- **Write a subset**: `bpy.data.libraries.write(path, {datablocks}, fake_user=True, path_remap="RELATIVE_ALL")` builds asset/library files from a session.
- **Find files**: `bpy.data.file_path_foreach(...)` (5.2 flags: `EXPAND_TOKENS` for UDIMs, `EXPAND_SEQUENCES`, `EXPAND_CACHES`), and `bpy.utils.blend_paths(absolute=True)` lists every external path.
- **Remap/relocate**: `bpy.ops.file.find_missing_files(directory=...)`, `make_paths_relative`, `pack_all`. Libraries: `lib.filepath = new; lib.reload()`.
- **Iterate every ID**: `bpy.data.all_ids` (5.2; order isn't stable in 5.3, so sort by name if output must be deterministic), and `bpy.data.orphans_purge(do_recursive=True)` for cleanup.

## Robustness rules
- One task per process where possible. Long Blender sessions leak (images, undo). `batch_process.py` reuses the process but resets with `read_factory_settings(use_empty=True)` / `open_mainfile`.
- Never write into the source folder by default. Use separate `--out`/`--save-to`, and write with `copy=True`.
- Make scripts idempotent: re-running replaces their own outputs (named prefixes, `exist_ok`).
- Log JSON, not prose: one object per file/job, so agents and CI can parse it cheaply.
- Pin the Blender version (5.2 LTS, or 5.3) for a project. Record `bpy.app.version_string` + hash (`bpy.app.build_hash`) in the outputs.
- Paths: `bpy.path.abspath("//x")` is relative to the **opened** .blend. In headless batches use absolute paths, or set them after `open_mainfile`.
- GPU in containers: Cycles CUDA/OptiX needs the NVIDIA container runtime. Otherwise use CPU. EEVEE needs a GPU/EGL even headless.

## CI recipe (GitHub Actions)
Download the Linux tarball (`https://download.blender.org/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz`), cache it, then `blender -b --factory-startup --python-exit-code 1 -P tests/run_all.py`. This repo's `.github/workflows/ci.yml` is a working example.




# blender-rendering

> Source file: `sources/blender/blender-skills/skills/blender-rendering/SKILL.md`


---
name: blender-rendering
description: Render with Blender 5.3 Cycles/EEVEE/Workbench - quality presets, GPU setup, adaptive sampling, denoising, light paths, color management (AgX, Khronos PBR Neutral, ACES), PNG/EXR/MP4 output, passes, the 5.0 compositor API, CLI and multi-camera batch rendering. Use for any still, animation or turntable render.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Rendering

The execution model is in `blender-core`. Scene lighting and cameras are in `blender-lighting-lookdev`.

## One call
```
scripts/render_batch.py -- --engine CYCLES --preset final --res 1920 1080 --out //render/hero_#### --frames 1
scripts/render_batch.py -- --preset preview --frames 1-120 --format MP4 --out //render/turntable
scripts/render_batch.py -- --cameras CamA CamB CamC --format EXR_MULTI --out //render/shots/
```
Presets: `preview` (Cycles 64 spp, threshold 0.05, 50% res; EEVEE 16), `final` (512 spp, 0.01; EEVEE 128 + raytracing), `product` (1024 spp, transparent background). GPU is picked automatically (OptiX > CUDA > HIP > Metal > oneAPI), and the denoiser matches (OptiX or OpenImageDenoise).

## Engine choice
| Engine | Use | Notes |
|---|---|---|
| Cycles | final quality, product, archviz, glass/SSS/caustics, baking | path tracer; set the GPU; adaptive sampling + denoise |
| EEVEE (5.x, ex-"Next") | fast look-dev, stylized, motion graphics, previews | ray-traced reflections/GI (`use_raytracing`), virtual shadow maps; needs a GPU even headless |
| Workbench | playblasts, clay/matcap reviews, QA sheets | instant, no lighting accuracy |
Engine ids: `CYCLES`, `BLENDER_EEVEE`, `BLENDER_WORKBENCH`.

## Cycles quality levers (ordered by impact)
1. **Adaptive sampling** (`adaptive_threshold` 0.01 final / 0.05 preview) + **denoise** (OIDN with albedo+normal passes, `denoising_input_passes="RGB_ALBEDO_NORMAL"`). Raising samples alone is the least efficient fix.
2. **Light paths**: interiors need diffuse bounces ≥ 4. Product shots: total 12, glossy 4, transmission 8–12 for glass. Clamp indirect 5–10 kills fireflies at a small energy cost.
3. **Light tree** (`use_light_tree`, on) for many lights. **Path guiding** (CPU only) for difficult indirect light.
4. Fewer, larger lights beat many small ones. Emissive meshes are noisier than area lights.
5. Persistent data (`render.use_persistent_data`) speeds up animations and turntables. Use `simplify` (max subdivision, texture limit) for previews.
6. 5.2: **texture cache** (`render.use_texture_cache`, `use_auto_generate_texture_cache`) cuts memory in texture-heavy scenes by generating `.tx` mip tiles.

## Color management (decide once per project)
- **AgX** (default): photographic, handles bright highlights. Looks: `AgX - Punchy`, `- Base Contrast`...
- **Khronos PBR Neutral**: shows albedo faithfully. Use it for product/e-commerce and asset reviews, and to match three.js `NeutralToneMapping`.
- **Standard**: graphics/UI/texture output that must match pixel values.
- **ACES 1.3 / 2.0**: VFX pipelines (plates, other DCCs).
- Use exposure (`view_settings.exposure`), not light power, for global brightness tweaks. Display device sRGB, or Display P3 / Rec.2100 for HDR delivery.

## Output formats
- Stills: PNG 8/16-bit (RGBA when the film is transparent) or JPEG for web previews.
- Comp/VFX: **EXR multilayer** (`EXR_MULTI`, DWAA 16-bit) with passes (Denoising Data, Cryptomatte, AO, Mist, Z). 5.0 renamed passes: `Diffuse Color`, `Depth`, etc.
- Video: render **frames first** (PNG/EXR), then encode (FFmpeg or the VSE), because a crash mid-MP4 loses everything. Direct MP4 is fine for previews. Set `image_settings.media_type` **before** `file_format` (5.0+).
- Transparent: `film_transparent=True` + PNG/EXR. A glass-only alpha needs `film_transparent_glass`.

## Compositor (5.0+ API)
```python
ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree"); scene.compositing_node_group = ng
ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl, glare, out = ng.nodes.new("CompositorNodeRLayers"), ng.nodes.new("CompositorNodeGlare"), ng.nodes.new("NodeGroupOutput")
ng.links.new(rl.outputs["Image"], glare.inputs["Image"]); ng.links.new(glare.outputs["Image"], out.inputs[0])
```
There's no Composite node anymore: the group output is the final image. Many node options are now **input sockets** (Glare `Type`, `Threshold`, `Strength`), so `--describe` them with `blender-geometry-nodes/scripts/gn_builder.py`. File Output node: `directory`, `file_name`, `file_output_items`.
5.3: the compositor is an **effects stack** (`scene.compositor_effects`, each with its own `node_group`, `enable_for_render`/`enable_for_preview`). `scene.compositing_node_group` still gets/sets the active effect's group. The Essentials **Bloom** node group restores the old EEVEE bloom.

## CLI rendering (render farms, CI)
- `blender -b scene.blend -E CYCLES -o //out/frame_#### -F PNG -s 1 -e 120 -a` renders an animation. `-f 10` renders a single frame. Python args go after `--`.
- `-- --cycles-device OPTIX` (or CUDA/HIP/METAL/ONEAPI) selects the device without Python.
- Split frames across machines with `-s/-e`, or with Placeholders + No Overwrite (`render.use_placeholder`, `use_overwrite=False`) on shared storage.

## Gotchas
- `scene.render.engine` enum under-reports (add-on engines). Assign in try/except (the script does).
- EEVEE in background still needs a GPU context. In CI without a GPU, use Cycles CPU or Workbench.
- `bpy.ops.render.render(write_still=True)` writes `render.filepath`. Without `write_still`, the result only lives in `Render Result`.
- Noise in glass/caustics: enable caustics only if needed (`caustics_refractive`), raise transmission bounces, or fake it with Thin Wall (5.2) for windows.
- Fireflies: clamp indirect, a filter glossy / blur glossy (`blur_glossy` 0.5–1), and bigger light sources.




# blender-retopology-uv

> Source file: `sources/blender/blender-skills/skills/blender-retopology-uv/SKILL.md`


---
name: blender-retopology-uv
description: Retopology and UVs in Blender 5.3 - auto retopo (Quadriflow, Decimate, planar), deformation edge flow, seams, unwrap (Angle Based, Minimum Stretch, Smart), pixel-margin packing, texel density measure/set, lightmap UV2, UDIMs, mirrored UVs. Use to turn sculpts/scans/AI meshes into game meshes or prep UVs for texturing/baking.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Retopology & UVs

The execution model is in `blender-core`.

## Retopology
**Automatic** (`scripts/auto_retopo.py -- --objects Sculpt --tris 8000 --method ...`) makes `<name>_low` and leaves the source hidden:
| Method | Use for | Notes |
|---|---|---|
| `quadriflow` | organic props, static characters, scans | clean quads. Voxel-remeshes first so the input is manifold (retries on the source if that fails); UVs are lost (re-unwrap) |
| `decimate` | background props, LODs, AI-generated meshes | keeps UVs/shape, gives triangles. Fast |
| `planar` | hard-surface CAD/boolean results | dissolves flat areas; keeps seams/sharp/material/UV borders |

**Manual** (hero characters, anything that deforms). Set up a new mesh object with a Shrinkwrap modifier (`PROJECT`, target = sculpt), snapping to `FACE_PROJECT` + `use_snap_project`, and the source in a different viewport color/x-ray. Clean loops with `mesh.relax_edge_loops` / `space_edge_loops_evenly` (LoopTools, built in since 5.3). Auto retopo isn't good enough for deforming hero meshes, because the edge flow below matters.

### Edge flow rules for deforming meshes
- Concentric loops around the eyes and mouth (≥3 rings). The nasolabial loop flows from the nose wing to the mouth corner.
- **3 loops** at every bending joint (elbow, knee, finger knuckles), plus a loop on each side to keep volume. The shoulder needs extra loops for raising the arm.
- Keep poles (3/5-edge verts) out of bending areas. Put them on flat, stiff regions (chest, back of skull).
- Distribute quads evenly, with density where deformation and silhouette need it. Use triangles only in hidden, non-deforming spots.
- Character tri budgets in 2026: mobile 5–15k, Roblox body ≤ 10.7k total, console/PC third-person 30–80k, hero/cinematic 100k+. Check the target in `blender-game-optimization`.

## UVs
1. **Seams**: hide them (under arms, inner legs, back of the head, under parts), follow hard edges, cut cylinders on the back side. Rule for game meshes: every hard edge (>~60°, `sharp_edge`) **must** be a UV seam, or the normal map shows artifacts. `scripts/uv_pack.py --seams-from-sharp 60` does this.
2. **Unwrap**: `--method seams` (Angle Based with marked seams), `--method min_stretch` (SLIM, 4.3+, least distortion on organics), `--method smart` (hard-surface/auto, `--angle 66`).
3. **Straighten** rectangular islands (Follow Active Quads, live only) so trims and pixel grids line up.
4. **Average island scale + pack** with margin in pixels: 2k → 8 px, 4k → 16 px, mobile 1k → 4 px. `--shape CONCAVE` gives the tightest pack (slow headless). The default `AABB` is instant.
5. **Texel density** (`scripts/texel_density.py --res 2048`): keep `spread` ≤ 1.3 within an asset. Set it with `--set <px/m>`; if `fits_0_1` is false, change res or density.
6. QA: `blender-asset-qa` reports zero-area UV faces and overlap %.

### Texel density targets (px/m; studio baselines, not laws)
| Context | px/m |
|---|---|
| First-person hero / weapons | 1024–2048 |
| First-person environment | 512–1024 |
| Third-person games | 512 (console/PC), 256 (mobile) |
| Top-down / strategy | 128–256 |
| Roblox | ~256–512 per texture: 5×5 studs → 256², 10×10 → 512², 20×20 → 1024² |
Everything in the same scene should share one density. The exception is hero assets, kept within 2x.

## Special cases
- **Mirrored/stacked UVs** save space but break unique bakes. Move the duplicate islands exactly +1 U (outside 0–1) during baking, then move them back. Their normal maps must be mirror-safe (tangent space handles it in engines with MikkTSpace).
- **Lightmap UV2** (`--lightmap`, gives `UVMap_Lightmap`): no overlaps, every island inside 0–1, generous margin. Unreal/Unity can generate their own; ship one only if the engine pipeline wants it. Keep UV0 active for texturing.
- **UDIMs** (film/hero): islands in tiles 1001+ (U offset 1 per tile). Texture node image `source="TILED"`. Game engines mostly don't support UDIMs.
- **Trim sheets**: unwrap the strips, then scale/move the islands onto the trim rows (V positions from the trim layout). Islands may exceed 0–1 in U for tiling.
- **Roblox**: exactly one UV set, all inside 0–1. Overlaps are allowed.

## Gotchas
- 5.0+: UV selection is shared across UV maps (`.uv_select_*` attributes). Old `BMLoopUV.select` code fails.
- `uv.*` operators run in Edit Mode and act on selected faces. Select everything first (scripts handle this).
- Headless `uv.pack_islands` with `CONCAVE`/`CONVEX` + rotation can take 2–25 s even on tiny meshes. Use `AABB` while iterating.
- Unwrap warning "failed to solve island": the island has no seams (closed shape). Add seams.
- Apply scale before measuring texel density, or the density reads wrong (the scripts use world space and already account for scale).




# blender-scene-setup

> Source file: `sources/blender/blender-skills/skills/blender-scene-setup/SKILL.md`


---
name: blender-scene-setup
description: Set up and audit Blender scenes the way studios do - units and real-world scale, collection layout, naming conventions (SM_/SK_/T_/M_), origins, linking vs appending, library overrides, asset libraries and catalogs, collection exporters, orphan/path cleanup. Use when starting a project, organizing a .blend, or before handoff/export.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Scene Setup & Hygiene

The execution model and verification steps are in `blender-core`.

## Procedure
1. Run `scripts/scene_audit.py` (add `--fix purge scale paths` only on files you own). It reports units, unapplied/negative scale, default names, objects in the scene root, missing images, orphans and far-off origins.
2. Set units: Metric, Unit Scale **1.0**, Length meters. Keep 1.0 even for Unreal/Roblox, because exporters handle the conversion (see `blender-export-pipelines`).
3. Build the collection layout (below). Every object must be in a named collection, never the scene root.
4. Name everything with the conventions below. Rename after every duplicate or join so no `.001` suffixes remain.
5. Set origins: props at the bottom-center (they sit on the ground at Z=0), characters at world origin between the feet, doors/hinges at the pivot.
6. Apply rotation and scale on meshes (Ctrl+A). Keep location unless the asset should export at the origin.
7. Re-run the audit. It's done when `issues` is empty or every remaining issue is intentional and explained.

## Collection layout (one asset per .blend, or one collection per asset)
```
ASSET_Crate
├── Crate_high      # sculpt / subdiv source (exclude from export)
├── Crate_low       # game mesh(es) SM_Crate, SM_Crate_LOD1..
├── Crate_bake      # cages, bake helpers
├── Crate_collision # UCX_SM_Crate_00 (UE) / Crate-col (Godot)
└── Crate_ref       # reference images/blockout (hide_render)
```
Use **Collection Exporters** (4.2+) to define the export once per collection, then re-export with one call:
```python
with bpy.context.temp_override(collection=col):
    bpy.ops.collection.exporter_add(name="IO_FH_gltf2")
ex = col.exporters[-1]; ex.export_properties.filepath = "//export/SM_Crate.glb"
with bpy.context.temp_override(collection=col):
    bpy.ops.collection.exporter_export(index=len(col.exporters) - 1)
```
`bpy.ops.wm.collection_export_all()` re-runs every collection exporter. 5.3: glTF exporters set the origin with `collection_center_mode` (`WORLD_ORIGIN`, `CENTER_MASS`, `OBJECT_POSITION`, `INSTANCE_OFFSET`). Collections also get one **importer** (USD only, `collection.importer_add` / `importer_import`) whose settings are saved in the .blend.

## Naming conventions (Unreal-style, accepted by all engines)
| Type | Pattern | Example |
|---|---|---|
| Static mesh | `SM_<Name>[_LOD#]` | `SM_Crate_LOD1` |
| Skeletal mesh / rig | `SK_<Name>` / `RIG_<Name>` (armature object `Armature` or `root`) | `SK_Hero` |
| Material | `M_<Name>` / instance `MI_<Name>` | `M_Wood_Oak` |
| Texture | `T_<Name>_<Suffix>`: `_BC` base color, `_N` normal, `_ORM` (R=AO G=Rough B=Metal), `_E` emissive, `_M` mask | `T_Crate_ORM` |
| Collision | UE `UCX_<Mesh>_##`, Godot suffix `-col`/`-colonly`/`-convcolonly` | `UCX_SM_Crate_00` |
| Bones/sides | `.L`/`.R` suffix (Blender mirror tools depend on it) | `upper_arm.L` |
| Actions | `<Rig>_<Clip>` | `Hero_Run` |
Use ASCII only, no spaces, and PascalCase or snake_case consistently across the project.

## Real-world scale reference (meters)
Door 2.0–2.1 × 0.9 · ceiling 2.4–2.7 · table 0.75 · chair seat 0.45 · counter 0.9 · stair rise 0.18 / tread 0.28 · adult human 1.7–1.8 (eyes 1.6) · car 4.5 × 1.8 × 1.5. Roblox: 1 stud ≈ 0.28 m; default character ≈ 5 studs tall. Wrong scale breaks physics, lighting falloff, DOF and texel density, so check `ob.dimensions` first.

## Linking, appending, overrides
- **Append** (`libraries.load(link=False)`) makes a local copy. Use it for one-off reuse.
- **Link** (`link=True`) is read-only, updates from the source and is what pipelines use. To edit a linked collection, add a library override: `ob.override_hierarchy_create(scene, view_layer, do_fully_editable=False)`. Only overridable properties (transforms, pose, and anything marked overridable) can change.
- Keep library paths relative (`//`). Check `bpy.data.libraries` for broken paths.

## Asset libraries
- Mark: `ob.asset_mark(); ob.asset_generate_preview()`. Metadata goes in `ob.asset_data` (`author`, `description`, `license`, `tags.new("wood")`, `catalog_id`).
- Catalogs live in `blender_assets.cats.txt` at the library root, one line per catalog: `UUID:Path/Sub:Simple Name`.
- Register a library with `prefs.filepaths.asset_libraries.new(name=..., directory=...)`. 5.2+: remote libraries via `use_remote_url` + `remote_url`. In 5.2 `active_asset_library` indices are offset by 2 ("All", "Essentials").
- Import method per library: `LINK`, `APPEND`, `APPEND_REUSE` (default; reuses already-appended data).

## Hygiene rules
- Purge orphans before shipping (`bpy.data.orphans_purge(do_recursive=True)`). Use fake users only on purpose.
- Image paths: relative (`file.make_paths_relative`), or pack for single-file delivery (`file.pack_all`).
- Never ship multi-user mesh data that has an unapplied per-object scale. Instances are fine, but bake scale before export.
- Hide helpers with `hide_render=True` **and** exclude them from export collections; viewport hiding alone isn't enough.
- One active scene per file for delivery. Extra scenes confuse exporters (`use_active_scene`).




# blender-sculpting

> Source file: `sources/blender/blender-skills/skills/blender-sculpting/SKILL.md`


---
name: blender-sculpting
description: Sculpting in Blender 5.3 - base-to-detail workflow, voxel remesh, dyntopo, multires, 5.x brush types, masks/face sets, symmetry, plus headless-safe procedural ops for agents (remesh, symmetrize, multires, inflate, noise detail, smooth) and the sculpt-to-game handoff. Use for organic models, characters, creatures, rocks and bake sources.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Sculpting

The execution model is in `blender-core`. The handoff goes to `blender-retopology-uv` → `blender-texture-baking`.

## Agents: what you can and can't do
- **Sculpt Mode operators crash Blender in background mode** (`-b`), including `mesh_filter`. Never enter Sculpt Mode headless.
- Headless or MCP: use `scripts/sculpt_ops.py` for object-level ops: `remesh=SIZE`, `symmetrize=+X`, `multires=N`, `inflate=D`, `detail=STR,SCALE`, `smooth=N`, `apply`. Combine these with Geometry Nodes (`blender-geometry-nodes`: SDF grid booleans/fillets, noise displacement) and shape modeling for procedural organic forms.
- Live sessions with a UI: brush strokes via `bpy.ops.sculpt.brush_stroke(stroke=[...])` need a 3D View region override and are fragile. Prefer procedural ops, then show the user with `look`. Hand detailed brushwork to the human.

## Professional workflow
1. **Base mesh / blockout**: primitives, metaballs, Skin modifier, or a low-poly base at real scale. Proportions first: compare with references and check against a human 1.75 m.
2. **Unify**: voxel remesh (`remesh=0.02` for a 2 m character, smaller for detail) fuses parts and gives even density. Repeat it while the big forms change.
3. **Primary forms** at low resolution (Grab, Snake Hook, Clay Strips, Inflate, Smooth). **Secondary** (muscle groups, folds) at medium resolution. **Tertiary** (pores, scratches, fabric weave) with Multires levels 4–6, or as normal/displacement maps.
4. **Dynamic topology** (`sculpt.dynamic_topology_toggle`): adds detail where you stroke. Good for concept sculpting, bad for final topology and multires (it destroys UVs/multires). Use voxel remesh + multires for production.
5. **Multires**: subdivide (`multires_subdivide`, Catmull-Clark) on a clean quad base (after retopo) to sculpt high detail that bakes back to the base level (`blender-texture-baking`, multires bake or high→low).
6. **Handoff**: export the high (or keep it in-file), retopo to `_low`, UV, bake normal/AO/curvature, then texture.

## Brushes (5.x: brushes are assets in the Essentials library)
| Purpose | `sculpt_brush_type` |
|---|---|
| Build volume | `CLAY_STRIPS`, `CLAY`, `CLAY_THUMB`, `LAYER`, `INFLATE`, `BLOB` |
| Shape / move | `GRAB`, `SNAKE_HOOK`, `ELASTIC_DEFORM`, `POSE`, `BOUNDARY`, `CLOTH`, `NUDGE`, `ROTATE`, `THUMB` |
| Details / edges | `DRAW`, `DRAW_SHARP`, `CREASE`, `PINCH` |
| Flatten / hard surface | `PLANE` (flatten/fill/scrape), `MULTIPLANE_SCRAPE` |
| Clean up | `SMOOTH`, `SIMPLIFY` (dyntopo), `DISPLACEMENT_ERASER`/`SMEAR` (multires) |
| Masking / grouping | `MASK`, `DRAW_FACE_SETS`; Expand (`sculpt.expand`), mask from cavity |
5.0 renamed `brush.sculpt_tool` → `sculpt_brush_type`. 5.1 folded the stroke options into `brush.stroke_method` (`DOTS`, `DRAG_DOT`, `SPACE`, `AIRBRUSH`, `ANCHORED`, `LINE`, `CURVE`). 5.2 moved automasking to `brush.mesh_automasking_settings` / `paint.mesh_automasking_settings`.

## Rules of thumb
- Sculpt at **real scale**, with scale applied. Brush radius is in screen space but strength and remesh sizes depend on scale.
- Use symmetry (`mesh.use_mirror_x`, radial: `mesh.radial_symmetry`) on characters until the asymmetry pass at the end.
- Face Sets organise parts (head, torso, hands). Hide them and mask by face set to isolate.
- Watch density: a 2 m character at voxel 0.005 is already millions of polys. Keep viewport FPS usable and work up in levels.
- Silhouette first. Check from several angles in flat matcap (`look` shading `solid`) before adding detail.
- Floaters/kitbash for hard-surface details on organic models: separate objects, combined at bake time.
- Before baking, run `blender-asset-qa` on the high (no inverted parts, no huge self-intersections in the bake range).

## References
[references/forms-and-bake-sources.md](references/forms-and-bake-sources.md): human proportions in meters and heads, form order (primary → tertiary), hard-surface sculpting (trim gestures, mask extract, face sets, mesh filters), multires rebuild/reshape, and preparing a high-poly bake source (density, cage, naming, exploding). Load it before character, creature or bake-source work.

## Gotchas
- `voxel_remesh` destroys UVs, vertex groups (unless preserve attributes) and multires levels. Do it before UVs/rigging.
- Multires + topology changes don't mix: never edit the base topology after subdividing (apply the base or rebuild).
- `symmetrize` on a non-centered object mirrors across the **object's local axis**. Center the origin on the symmetry plane first.
- Sculpting on shape keys: enable `use_shape_key_edit_mode` and sculpt on the active key (facial work, `blender-facial-shapekeys`).




# blender-sculpting — reference: forms-and-bake-sources.md

> Source file: `sources/blender/blender-skills/skills/blender-sculpting/references/forms-and-bake-sources.md`


# Forms, proportions, hard-surface sculpting, bake sources (operators verified in Blender 5.2.3)

## Human proportions (art canon, real scale in m)
| | Value |
|---|---|
| Height | adult ~1.75 m (male) / ~1.62 m (female). Model at real scale |
| Heads tall | realistic 7.5 · heroic 8–8.5 · stylized 5–7 · anime teen 6.5–7 · chibi 2–4. Head ≈ 0.22–0.23 m |
| Vertical landmarks | half height = pubis/greater trochanter. Nipples ≈ 2 heads from the top, navel ≈ 3, crotch ≈ 4. Knee ≈ halfway hip → sole |
| Arms | span ≈ height. Elbow at the waist, wrist at the crotch, fingertips mid-thigh (arms down) |
| Widths | shoulders ≈ 2 heads (male), 1.75 (female). Hips ≈ 1.5 (male), 1.75–2 (female) |
| Hand / foot | hand ≈ face height (chin → hairline). Foot ≈ forearm length (~0.26 m) |
| Face | eyes at half the head height, one eye-width apart. Nose base halfway brow → chin. Ears from brow to nose base. Mouth corners under the pupils |
Check proportions in an orthographic front/side view against a 1.75 m reference before any detail. Bad primary forms can't be saved by tertiary detail.

## Silhouette and form order
1. **Gesture/primary**: the big masses (ribcage, pelvis, skull as boxes/eggs), tilts and rhythm. They should read at 5% of screen.
2. **Secondary**: muscle groups, fat pads, bony landmarks (clavicle, iliac crest, kneecap, elbow), cloth folds. Work from planes, not blobs: flatten with `PLANE`, then soften.
3. **Tertiary**: skin pores, wrinkles, scratches, weave. Use Multires level 4–6 or (for games) normal/displacement maps from alphas.
Sculpt from reference, check every few minutes in a flat matcap from several angles, and turn the model upside down/mirrored to see errors fresh.

## Hard-surface sculpting (concepts, kitbash, organic-mechanical)
- **Trim gestures** cut or extrude crisp shapes: `sculpt.trim_box_gesture` / `trim_lasso_gesture` / `trim_line_gesture` (`trim_mode` DIFFERENCE/UNION/JOIN, `trim_solver` EXACT/FLOAT/MANIFOLD). `sculpt.project_line_gesture` flattens to a line.
- **Masks to parts**: paint a mask (or `sculpt.mask_from_cavity`), then `mesh.paint_mask_extract` (new shell object with thickness) or `mesh.paint_mask_slice` (split). `sculpt.face_set_extract` does the same per face set. Ideal for armor plates on a body.
- **Panels**: Face Sets (`sculpt.face_sets_init` by loose parts/normals/UV seams) + `sculpt.expand` for clean borders. Then `sculpt.mesh_filter(type="SHARPEN"|"RELAX_FACE_SETS"|"SURFACE_SMOOTH")` to crisp or relax along them.
- **Remesh in between**: `object.voxel_remesh` fuses cuts. 5.2 interpolates color attributes during voxel remesh, which is less scrambling but a bit blurrier.
- For production game props, hard-surface is usually polygon modeling (`blender-hardsurface-modeling`). Sculpt hard-surface for concepts and organic/mechanical blends.

## Multires tricks
- `object.multires_rebuild_subdiv` recovers subdivision levels from an imported dense mesh that came from a subdivided base. `object.multires_unsubdivide` finds a lower base from a dense uniform mesh.
- `object.multires_reshape` moves the detail of one mesh onto another with the same base topology (e.g. after a retopo with identical base).

## Preparing a high-poly bake source (→ `blender-texture-baking`)
- **Watertight where rays land**: no holes, no inverted parts (run `blender-asset-qa` on the high with `--profile render`). Overlapping floaters are fine (they bake as surface detail), interpenetrating thin shells are not (AO and normal leaks).
- **Density**: at least ~1 high-poly face per texel of the target map over the region. A 2k map on a 1 m prop needs about 2–4 M faces at the detail. Decimate the high (`Decimate` collapse 0.2–0.4) before baking to cut memory: normals survive it.
- **Same silhouette**: the low must envelope the high within the cage distance (1–2% of the object size). Bevel or chamfer high-poly edges so normals have something to capture (0.5–2 mm on props).
- **Naming for bake-by-name**: `Crate_high` / `Crate_low`, one pair per exploded part. Explode overlapping parts (move apart) before baking, or use bake groups, so the AO/normal of one part doesn't project onto another.
- Apply symmetry and scale. Keep the high in its own collection, excluded from export.
- External bakers (Marmoset, Substance): export the high as `.ply`/`.fbx` with smooth normals, triangulated low with tangents (`blender-export-pipelines`).




# blender-simulation

> Source file: `sources/blender/blender-skills/skills/blender-simulation/SKILL.md`


---
name: blender-simulation
description: Physics in Blender 5.3 - rigid bodies (density mass, shapes, bake to keys), classic cloth presets and pinning, new node-based Cloth/Hair Dynamics (XPBD, Collider, effectors), Mantaflow fluids, hair curves, GN simulation zones, headless baking. Use for destruction, drapes, flags, falling objects, liquids, smoke, hair motion.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Simulation

The execution model is in `blender-core`. Procedural sim zones are in `blender-geometry-nodes`.

## One call
```
scripts/sim_setup.py -- --rigid --active Crate1 Crate2 --passive Floor --density 500 --frames 1 120 --bake --to-keys
scripts/sim_setup.py -- --cloth Flag --preset cotton --pin Pin --colliders Pole --bake
scripts/sim_setup.py -- --gn-cloth Sheet --colliders Table --set Bendiness=0.5 Stretchiness=0.1 --bake
```
`--bake` steps through every frame in order (this works headless for point caches **and** GN simulation zones) and reports final positions and `min_z`, so you can verify contact. `--to-keys` turns rigid-body motion into keyframes for engines.

## Choose the solver
| Need | Use |
|---|---|
| Falling/stacking/destruction | Rigid Body (Bullet). Pre-fracture with Cell Fracture (extension) or GN Voronoi |
| Clothing, flags, drapes (production-proven) | Classic **Cloth** modifier + Collision modifiers |
| New node-based cloth/hair, custom forces, procedural setups | **Cloth Dynamics (Experimental)** / **Hair Dynamics** assets (5.2, XPBD) |
| Liquids, smoke, fire | Mantaflow fluid domain + flow/effector (`fluid.bake_all`) |
| Hair grooms | Curves objects + hair node assets (`procedural_hair_node_assets`), Hair Dynamics for motion |
| Growth, trails, custom per-frame logic | GN Simulation zone |
| Soft jiggle for games | bones with spring/jiggle in-engine, or Wiggle-style constraints baked to keys |

## Rigid bodies
- Real scale and real mass matter: mass = volume × density (wood 500–700, concrete 2400, steel 7850, plastic 950 kg/m³). The script computes it.
- Collision shape: `CONVEX_HULL` for dynamic objects (fast, stable), `MESH` only for **passive** concave colliders, and primitives (`BOX`, `SPHERE`, `CAPSULE`) when they fit.
- Stability: substeps 10 and iterations 10 (set by the script). Use a small collision margin (1 mm). Avoid objects starting interpenetrated.
- Export: bake to keyframes (`--to-keys`; the built-in `rigidbody.bake_to_keyframes` needs a UI, so the script samples `matrix_world` itself), then export the actions (`blender-export-pipelines`).

## Classic cloth
- Presets (from Blender's): cotton, denim, leather, rubber, silk. The mesh needs even quad density (2–5 cm edges for clothing). Use a subdivided plane or retopologized garment, never ngons.
- **Pinning**: vertex group with weight 1 = pinned (`settings.vertex_group_mass`). Animate pinned verts with hooks/armature.
- Collisions: colliders get a `COLLISION` modifier (thickness 1–5 mm), plus self-collision for folds. Raise `quality` (steps) for fast motion.
- Apply cloth as a shape (`modifier_apply_as_shapekey`) or bake to an Alembic/point cache for render. Games: bake to bones, or apply a static drape.

## Node-based dynamics (5.2, experimental)
- Assets live in `datafiles/assets/nodes/geometry_nodes_dynamics_assets.blend`: `Cloth Dynamics (Experimental)`, `Hair Dynamics`, `Collider`, `Set Effector`, `Custom Force`, `Custom Effector`. The script appends them.
- Cloth inputs include `Pin Group` (attribute), `Stretchiness`, `Bendiness`, `Substeps` (5), `Constraint Steps` (15), `Mass`, `Friction`, `Collision Radius`, `Linear Damping`, `Gravity`, `Tearing` (+ mode/threshold), `Effectors Collection`, `Effectors` (bundle).
- Colliders: put a `Collider` modifier on each collider object and add those objects to the collection fed into `Effectors Collection` (the script does both).
- Hair: Add → Empty Hair sets up the surface + `Capture Rest Geometry`. Hair Dynamics reads the rest/deformed surface through geometry bundles.
- Limits (5.2): no self-collision yet, no built-in wind/turbulence (build a `Custom Force`). Interfaces may change, so pin the Blender version in production.
- The solver itself (`GeometryNodeXPBDSolver`) takes a `World` bundle, `Delta Time`, `Substeps`, `Constraint Iterations`. Building directly on it is advanced; start from the assets.

## Fluids (Mantaflow) quick setup
Domain object (`FLUID` modifier `fluid_type="DOMAIN"`, `domain_type="LIQUID"|"GAS"`), resolution 64 preview / 128–256 final, cache directory set and `cache_type="ALL"` for headless; flow objects `fluid_type="FLOW"` (`flow_type` LIQUID/SMOKE/FIRE, `flow_behavior` INFLOW/GEOMETRY); obstacles `EFFECTOR`. Bake with `bpy.ops.fluid.bake_all()` under a context override with the domain active. This is slow. Test at low resolution first.

## Rules
- Simulations are frame-rate and scale dependent. Set `scene.render.fps` and the scale before tuning.
- Always bake before rendering/exporting, and never rely on viewport playback order.
- GN simulation zones: bake per modifier (`mod.bakes`, `object.geometry_node_bake_single`), or step frames sequentially (script) in background.
- Point caches in background: stepping frames from `frame_start` fills the cache. `ptcache.bake_all(bake=True)` needs a valid context.
- Verify with `look(mode="frames")` plus the numbers (`min_z` ≈ the collider top = contact, no tunnelling).

## Gotchas
- Objects tunnelling through colliders: thin colliders, too few substeps, or too-fast motion. Thicken, raise substeps/quality, or use a bigger collision distance.
- Exploding cloth at frame 1: starting interpenetration or a zero-area face. Run `blender-asset-qa`, offset the start.
- Rigid body world cache ranges are separate from the scene range (the script syncs them).
- Changing anything (frame range, settings) invalidates caches. Re-bake.




# blender-stylized-npr

> Source file: `sources/blender/blender-skills/skills/blender-stylized-npr/SKILL.md`


---
name: blender-stylized-npr
description: Stylized / NPR looks in Blender 5.3 - toon and cel shading (bands, shadow tint, rim, hard specular), anime faces with custom normals, inverted-hull outlines with smoothed outline normals for game engines, Line Art and Freestyle lines, Grease Pencil drawing, unlit export. Use for anime, cartoon, comic, cel-shaded or outlined styles.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Stylized / NPR

The execution model is in `blender-core`. Base colors still come from `blender-pbr-materials`/`blender-texturing`. This skill replaces how they're lit.

## One call each
```
scripts/toon_setup.py -- --objects Hero Sword --bands 2 --rim 0.4 --outline 0.004
scripts/toon_setup.py -- --objects Hero --bands 3 --spec 0.3 --smooth-normals      # + engine outline data
scripts/toon_setup.py -- --objects Hero --lighting scene                           # EEVEE: all lights + cast shadows
scripts/toon_setup.py -- --line-art --outline 0                                    # scene-wide Line Art
scripts/toon_setup.py -- --objects Hero Sword --remove --line-art                  # exact restore
```

## toon_setup.py
- Inserts an `NPR_Toon` emission group between each material's Principled base color and the output, and records the original surface link for `--remove`. Re-running updates values in place.
- **`--lighting key`** (default, Cycles + EEVEE): shading = N·L against one sun (`--light`; `NPR_Key` is created if there's none). Drivers follow the sun's rotation, so rotate the sun to art-direct the shadow shape. This is how engine toon shaders work, and the look matches after export.
- **`--lighting scene`**: Shader to RGB on a white diffuse, so every light and cast shadow shapes the bands. **EEVEE only.** Measured: in Cycles, Shader to RGB returns a constant regardless of light (identical render at 0, 3 and 10 W/m² sun).
- Bands: 2 (lit/shadow, classic anime) or 3 (adds a mid band 0.45 above `--threshold`). `--softness` (0.02) is the half-width of the band edge, so 0 aliases. `--shadow-tint` multiplies the base color: use cool and saturated (0.6, 0.55, 0.75), never grey/black, because grey shadows read as dirty.
- `--rim` (0–1) adds a lit-side rim, and `--spec` (0–1) a hard Blinn highlight disc (0.2–0.4 for hair/metal, 0 for skin).
- Sets **view transform Standard**: AgX/Filmic desaturate and compress flat colors, so the albedo you pick is the pixel you get only under Standard. The original is restored on `--remove`.

## Outlines (pros use several at once)
| Method | Where it works | Notes |
|---|---|---|
| Inverted hull (`--outline`, m) | Cycles, EEVEE, engines | Solidify outward, flipped normals, outline slot, Backfacing→transparent. Width 2–6 mm on a 1.75 m character. `--outline-group` = vertex group for width (taper toward tips, 0 inside the mouth) |
| `--smooth-normals` | engine outline shaders | `NPR_OutlineNormal` corner color = position-welded normal in tangent space (0.5 + 0.5n). Hard edges/UV splits no longer open gaps. Decode `n = TBN·(c·2−1)` |
| Line Art (`--line-art`, Grease Pencil) | renders | contour + crease + intersection from the camera. Needs a scene camera. `--line-radius` (m) |
| Freestyle | renders | `scene.render.use_freestyle = True`, `line_thickness` px. Slowest, most options |
Known hull limits: lines at intersections and inner creases are missing (use Line Art for those in renders), and hard-edged meshes split the hull. In Blender, merge by distance before the Solidify. In engines, use `--smooth-normals`.

## Anime faces and hair
- Face shadows from real normals look blotchy. Transfer **custom normals** from a simple ellipsoid proxy: a Data Transfer modifier with `use_loop_data=True`, `data_types_loops={'CUSTOM_NORMAL'}`, `loop_mapping='POLYINTERP_NEAREST'` (no auto smooth needed since 4.1), masked by a face vertex group. Engines import the custom normals (FBX/glTF export normals).
- For a stylized nose/cheek shadow, many games use an SDF face shadow texture sampled with the light angle in-engine. Author it as a grayscale threshold map, not in the node tree.
- Hair: a strong `--spec` plus a hand-painted highlight band ("angel ring") in the base color texture.

## Grease Pencil (5.x API)
```python
gp = bpy.data.grease_pencils.new("Ink"); ob = bpy.data.objects.new("Ink", gp); scene.collection.objects.link(ob)
mat = bpy.data.materials.new("Ink"); bpy.data.materials.create_gpencil_data(mat); gp.materials.append(mat)
drawing = gp.layers.new("Lines").frames.new(1).drawing
drawing.add_strokes([3]); s = drawing.strokes[0]
for i, p in enumerate(s.points): p.position, p.radius = (i * 0.5, 0, 0), 0.01   # radius in m
```
Strokes expose `cyclic`, `material_index`, `fill_id`, `hide_stroke`. Raw attributes: `drawing.attributes` (`position`, `radius`). `GreasePencilv3`/`grease_pencils_v3` are gone (5.0). 5.2 Line Art can emit fill strokes (`fill_strokes`).

## To game engines
Node toon shading doesn't export. Export the base color textures and rebuild the toon ramp in the engine (UE material/post-process, Unity URP toon shader, Godot `ShaderMaterial`), driven by the same sun direction. Ship the hull as a second material slot (apply the modifier), or as `NPR_OutlineNormal` for a shader outline pass.
For flat, unlit assets in glTF, use a **Background** shader, or Light Path *Is Camera Ray* mixing Transparent→Background: both export as `KHR_materials_unlit`. Emission exports as emissive on a black base, not unlit (measured).

## Gotchas
- Apply scale before `--outline`: Solidify thickness is in object space.
- Bloom and AO fight the flat look. Keep the world dim and uniform, and use one key light plus maybe a rim light.
- `--lighting scene` bands shift with light energy (luminance 0.3 ≈ threshold 0). Raise/lower `--threshold` instead of the light power.




# blender-texture-baking

> Source file: `sources/blender/blender-skills/skills/blender-texture-baking/SKILL.md`


---
name: blender-texture-baking
description: Bake texture maps in Blender 5.3 Cycles - high-to-low normal maps with cage/extrusion, AO, curvature, ID, thickness, base color/roughness/metallic from procedurals, ORM packing, OpenGL vs DirectX, margins, GPU baking, fixing skewing/waviness/seams. Use when transferring sculpt or high-poly detail to game meshes or converting procedural materials to textures.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Texture Baking (Cycles)

The execution model is in `blender-core`. UVs come from `blender-retopology-uv` and materials from `blender-pbr-materials`.

## One call
```
scripts/bake_maps.py -- --low SM_Crate --high Crate_high Crate_bolts --maps normal ao curvature id \
   --res 2048 --samples 64 --margin-px 16 --pack-orm --out //textures
```
Self-bake (procedural → textures, no `--high`): `--low SM_Crate --maps basecolor roughness metallic normal --pack-orm`.
The script picks the GPU (OptiX/CUDA/HIP/Metal/oneAPI) and falls back to CPU, creates the target images with correct color spaces, cleans up its temporary nodes, and saves `T_<name>_<N|AO|CURV|BC|R|M|ORM...>.png`.

## Preparation checklist (most bake bugs come from this list)
1. **Low poly**: UVs unwrapped, no overlaps (stacked/mirrored islands moved +1 U), padding ≥ 8 px at the bake resolution, scale applied.
2. **Hard edges = UV seams** on the low poly. Use either smooth shading with the bake handling gradients, or hard edges split at seams. Never put a hard edge inside a UV island.
3. **Triangulate the low poly the same way the engine will**, or export the triangulated mesh. Mismatched triangulation shows as shading seams.
4. **High poly** covers the low completely and pokes out of it only a little. Floaters (bolts, panel details) can hover just above the surface, but must stay within the extrusion distance.
5. **Names**: `X_low` / `X_high` pairs. Bake per part, or explode the parts apart (move each pair along an axis) so neighbouring parts don't project onto each other, then put them back.
6. Apply modifiers on the high poly as needed (multires and subd are evaluated automatically).

## Rays: extrusion vs cage
- `--extrusion` (meters) pushes the ray origin outward from the low surface. It must be **greater than the farthest distance the high poly sticks out** of the low. The default is 2% of the low's diagonal; `max_ray_distance` is 2 × extrusion.
- **Cage** (`--cage Crate_cage`): a copy of the low with the same topology, inflated (Displace/"Push"). Use it when uniform extrusion fails (sharp concave corners, thin parts). Edit the cage locally where rays miss.
- Too small: holes or missing details. Too large: other parts of the mesh project in (intersections, "ghosting").

## Map guide
| Map | Space | Notes |
|---|---|---|
| normal | Non-Color, tangent, OpenGL (`--directx` for Unreal) | 16-sample AA is plenty; 8-bit PNG is fine for games |
| ao | Non-Color | 64–256 samples; bake with the high only (no ground) unless contact AO is wanted |
| curvature | Non-Color, 0.5 = flat | derived from the baked normal (convex white / concave dark); drives edge wear |
| id | sRGB | one flat color per high-poly **material**; use materials as masks |
| thickness | Non-Color | AO with inside rays; dark = thin; for SSS/translucency masks |
| basecolor/metallic/opacity | via emission override | reads the Principled inputs of the source materials (also procedural chains) |
| roughness, emit, combined | native Cycles passes | combined = lit result (lightmaps, stylized) |
| position | float | gradient masks |
ORM = R:AO G:Roughness B:Metallic, the glTF/Unreal standard. Unity uses a different packing (`blender-pbr-materials`).

## Fixing common artifacts
| Symptom | Cause | Fix |
|---|---|---|
| Wavy lines on cylinders | low poly too low, smoothing gradients | add segments, use a cage, or more support on the low |
| Skewed details (bolts lean) | ray direction follows the averaged low normals | hard edges + seams, a cage, or bake the floater separately |
| Black/garbage areas | rays miss or hit the back faces | raise extrusion, fix flipped normals (`blender-asset-qa`), check high coverage |
| Seams visible in engine | margin too small, hard edge without a seam, different tangents | margin ≥ 16 px @2k, seams at hard edges, export tangents (MikkTSpace) |
| Details from a neighbouring part | parts too close | explode the bake, or bake per object pair |
| Inverted green look in engine | OpenGL/DirectX mismatch | `--directx` for Unreal, or flip G in the texture importer |
| Stepping/banding | 8-bit with large flat gradients | bake to 16-bit (`float_buffer`) and dither on export |

## Baking non-PBR data
- **Vertex colors**: `bake.target = "VERTEX_COLORS"` with an active color attribute (useful for mobile and Roblox-free shading).
- **Lightmaps**: bake `combined` onto UV2 (`--uv-layer UVMap_Lightmap`) with the scene lights.
- **Multires** (no separate high object): `bake.use_multires=True`, `bake.type="NORMALS"|"DISPLACEMENT"|"VECTOR_DISPLACEMENT"`, `bake.use_lores_mesh=True`, then `bpy.ops.object.bake_image()`. The viewport level is the low, the sculpt level is the high.

## Gotchas
- The target image must be the **active** Image Texture node in **every** material of the low object (the script handles this).
- Baking in Cycles uses the active UV map (`--uv-layer` to pick).
- Images aren't saved automatically: `img.save()` or `save_render`. Packed or internal images disappear on reload.
- 5.2: the Cycles texture cache (`.tx`) is for render memory and doesn't affect bake results.
- Run `blender-asset-qa` on low + high first, because flipped normals and floating chunks produce most bake garbage.




# blender-texturing

> Source file: `sources/blender/blender-skills/skills/blender-texturing/SKILL.md`


---
name: blender-texturing
description: Texture authoring in Blender 5.3 - smart-material layers (edge wear, cavity grime, dust, rust, roughness breakup) from curvature/AO masks, z-fight-safe decal and sticker placement, trim sheets, tiling + vertex-color blends, texture painting, baking the look to game texture sets. Use when a material needs wear, dirt, a decal, trims or hand painting, not just wiring.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Texturing

The execution model is in `blender-core`. Material wiring and measured values are in `blender-pbr-materials`, and bakes are in `blender-texture-baking`. This skill authors the *surface story*: where paint chips, where dirt collects, what's printed on it.

## One call each
```
scripts/smart_material.py -- --objects Crate --wear 0.5 --grime 0.4 --dust 0.3
scripts/smart_material.py -- --objects Crate --rust 0.6 --under-color 0.3 0.29 0.28    # rusty iron
scripts/smart_material.py -- --objects SM_Crate --wear 0.5 --curvature-map //tex/T_Crate_CURV.png --ao-map //tex/T_Crate_AO.png
scripts/decal.py -- --target Wall --at 0 -0.1 1.5 --image //decals/hazard.png --size 0.4
scripts/smart_material.py -- --objects Crate --remove                                  # exact restore
```

## How pros layer a material
Start with a clean base (correct albedo/roughness, `blender-pbr-materials`), then stack from the inside out: **base → edge wear → rust → grime → dust**. Each layer has a physical cause:
| Layer | Mask (cause) | Look |
|---|---|---|
| Edge wear | convex curvature (edges get hit) + chip noise | reveals the under-material: bare metal, primer, raw wood |
| Rust | cavities and worn edges + blotch noise | orange-brown, metallic 0, roughness ~0.85 |
| Grime | concave curvature + (1 − AO) (dirt collects where it can't be wiped) | dark, rougher, not metallic |
| Dust | world up-facing normal × patch noise (it settles from above) | light, roughness ~0.9 |
| Breakup | fine noise on roughness (±25%) | the cheapest realism win; never ship a flat roughness value |
Pure curvature looks procedural and even. Always multiply in noise so wear is heavy in some places and absent in others. Less is more: wear 0.2–0.4 reads as "used", and 0.7+ reads as "abandoned".

## smart_material.py
- Inserts one `TX_Layers` group in front of every Principled BSDF (Base Color, Roughness, Metallic) and records the originals, so `--remove` restores links and values exactly. Re-running updates values in place. All layer amounts stay inputs on the group node, so you can tweak them there.
- **Curvature**, live and portable (Cycles + EEVEE, no bake): the `TX_Curvature` point attribute is the mean elevation of the neighbours within `--edge-width` (m, default 0.02). It's density-independent: band ≈ edge width. Set the width to roughly the bevel width (1–3 cm on props, 5–10 cm on buildings). Cost: ~1.5 s per 30k verts.
- It needs **mid-poly density** (bevels/supports). When the median edge is > 4× the edge width, the result carries a `note`: wear would smear across whole faces. On low-poly game meshes, bake from the high (`bake_maps.py --high ... --maps normal ao curvature`) and pass `--curvature-map`/`--ao-map` (loaded as Non-Color, read through `--uv`).
- Noise is in **object space** (`--scale` = feature size in m), so masks stick to the asset when it moves. Mirrored/linked duplicates share the pattern, so vary `--scale` or the object if that shows.
- Colors are sRGB 0–1. Defaults: steel under paint (0.56, 0.57, 0.58, metallic 1, roughness 0.35). For wood under paint, use `--under-color 0.45 0.32 0.2 --under-metallic 0 --under-roughness 0.7`.

## To game engines
Engines don't run Blender node trees. Bake the result into a texture set: `bake_maps.py -- --low SM_Crate --maps basecolor roughness metallic normal --pack-orm` (self-bake, no `--high`). Then `build_pbr_material.py --textures` and export. Check the result with `blender-asset-qa` and a lit `look`.

## Decals (decal.py)
- Places a subdivided plane at the closest surface point to `--at`, oriented to the normal and spun by `--rotation`. A Shrinkwrap (project, above surface) keeps it `--offset` (2 mm) off the surface. It's parented, has no shadow, uses Dithered alpha, and its height follows the image aspect.
- It measures the gap at every triangle like `blender-asset-qa` does, and doubles `--subdiv` (to 128) until flat triangles stop dipping over convex creases. The result reports `gap_min_m`/`gap_max_m`. Never place decals at 0 offset: that's guaranteed z-fighting.
- Games: mesh decals cost a draw call each and need alpha sorting. Merge decals that share an atlas into one mesh, use engine projectors (UE Decal Actor, Unity URP Decal Projector, Godot `Decal`) for dynamic ones, or bake them into the base texture.

## Trim sheets, tiling, painting
Trim sheets, tiling with vertex-color blends, hand/texture painting (5.2 brush assets) and headless pixel writes: [references/trims-tiling-painting.md](references/trims-tiling-painting.md).

## Gotchas
- Mask textures (curvature, AO, roughness, ID) must be **Non-Color**. The script forces it, but hand-made nodes often don't.
- Apply scale before computing curvature or setting `--scale`. Both are world-sized.
- `TX_Curvature` is mesh data. Applying modifiers or remeshing afterward invalidates it, so re-run after topology changes.
- Viewport EEVEE vs Cycles: identical masks (no Bevel/Pointiness/AO shader nodes are used, because those are Cycles-only or screen-space).




# blender-texturing — reference: trims-tiling-painting.md

> Source file: `sources/blender/blender-skills/skills/blender-texturing/references/trims-tiling-painting.md`


# Trim sheets, tiling blends, texture painting (verified in Blender 5.2.3)

## Trim sheets (environment and hard-surface kits)
- One texture holds horizontal **strips** (trims) that tile in U: panels, edges, bolts, pipes, rails. Many meshes share one material, which means few draw calls, high texel density, and consistent wear.
- Layout: a 2048² or 4096² sheet with strip heights in powers of two (32/64/128/256/512 px), so mips don't bleed. Put the most-used trims tallest. Leave 4–8 px gutters.
- Model with UV-friendly pieces: each face's UVs go into exactly one strip, with U running along the length. Keep the kit's **texel density** fixed (`blender-retopology-uv` `texel_density.py`, e.g. 512 px/m) and let U overrun 0–1 to tile.
- Snap an island to a strip with numpy (`v0`/`v1` are the strip's bounds, 0–1 from the bottom):
```python
uv = me.uv_layers.active.uv; a = np.empty(len(uv) * 2, np.float32); uv.foreach_get("vector", a)
a = a.reshape(-1, 2); sel = ...  # loop indices of the island
a[sel, 1] = v0 + (a[sel, 1] - a[sel, 1].min()) / np.ptp(a[sel, 1]) * (v1 - v0)
uv.foreach_set("vector", a.ravel())
```
- Unique hero assets still get unique textures. Trims are for kits, architecture and vehicles' repeated parts.

## Tiling materials + vertex-color blends (large surfaces)
- Tiling textures (concrete, brick, ground) + a **color attribute** that blends a second layer (moss, dirt, wet). This keeps resolution infinite and memory tiny. Paint the mask in Vertex Paint (5.2: spherical falloff draws a surface-aligned cursor), or compute it (`blender-weather-fx` `--vertex-mask`, slope/height masks in `blender-environment-kits`).
- Height-blend instead of a linear fade: `t = clamp((hB − hA + (mask·2 − 1)) · contrast + 0.5)`. The second layer fills the cracks of the first first, which looks natural. The node is `ShaderNodeVertexColor` (`layer_name`).
- Engines get the mask as COLOR_0 (glTF exports the active color attribute, `export_vertex_color`). Rebuild the blend in the engine shader.

## Texture painting (live session with UI)
```python
img = bpy.data.images.new("T_Hand_BC", 2048, 2048)          # or load the baked base color
tex = mat.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = img
mat.node_tree.nodes.active = tex                           # the active image node is the paint target
bpy.ops.object.mode_set(mode="TEXTURE_PAINT")
bpy.ops.brush.asset_activate(asset_library_type="ESSENTIALS",
    relative_asset_identifier="brushes/essentials_brushes-mesh_texture.blend/Brush/Paint Hard")
ts = bpy.context.tool_settings.image_paint; ts.mode = "IMAGE"; ts.canvas = img   # or "MATERIAL"
```
- Essentials texture brushes include `Paint Hard`, `Paint Soft`, `Airbrush`, `Blur`, `Smear`, `Clone`, `Fill`, `Mask`, `Erase Hard`, `Paint Pixel Art`.
- Strokes from Python are fragile (`paint.image_paint(stroke=[...])` needs a 3D View region). Agents should set up the canvas and brushes and let the human paint, or write pixels directly.
- **Save images explicitly** (`img.filepath_raw = ...; img.save()`). Painted images live only in memory. 5.2 autosave covers texture paint sessions, but don't rely on it.
- Projection painting from a photo: `paint.project_image(image=...)` projects onto the mesh from the view (UI only). `ts.seam_bleed` (px) hides UV seams, and `ts.use_occlude` stops paint going through.

## Headless pixel writes (masks, IDs, procedural stencils)
```python
a = np.zeros((h, w, 4), np.float32); a[..., 3] = 1; a[y0:y1, x0:x1, 0] = 1   # rows = y from the bottom
img.pixels.foreach_set(a.ravel()); img.update(); img.save()
```
5.2 adds the `imbuf` module (`imbuf.new((w, h))`, `load`, `write`, `with_buffer` for buffer-protocol access, `quality`/`compress`) for file I/O without creating an Image data-block.




# blender-time-of-day

> Source file: `sources/blender/blender-skills/skills/blender-time-of-day/SKILL.md`


---
name: blender-time-of-day
description: Time of day and atmosphere in Blender 5.3 - measured sky + sun for dawn, morning, noon, golden hour, sunset, blue hour, overcast, night/moonlight with stars and city glow, exposure balance, height fog from visibility, god rays, Cycles vs EEVEE volumes, compositor grade, stylized moods (cyberpunk neon, horror, underwater, desert). Use for any day/night, sunset, foggy or mood lighting scene.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Time of Day & Atmosphere

The execution model is in `blender-core`. Studio and product lighting are in `blender-lighting-lookdev`, render settings in `blender-rendering`, and rain, snow, wetness and lightning in `blender-weather-fx`.

## One call
```
scripts/scene_mood.py -- --time golden                       # sun 6 deg, warm, long shadows
scripts/scene_mood.py -- --time night --fog-visibility 250   # moonlight + stars + haze
scripts/scene_mood.py -- --time noon --overcast 0.8          # soft grey day
scripts/scene_mood.py -- --mood cyberpunk                    # moonless, neon rim pair, fog, bloom
scripts/scene_mood.py -- --time morning --fog-visibility 120 --fog-height 4   # valley fog
```
Times: `noon morning afternoon golden sunrise sunset blue_hour night moonless`. Moods: `cyberpunk horror underwater desert` (each sets defaults that explicit flags override). Override the sun with `--elevation DEG` (negative = below the horizon) and `--heading DEG` (0 = +Y, 90 = +X). If you leave out `--heading`, the sun sits 135° from the camera's view direction, which gives side/back light that shows form. Front light looks flat.

The script builds `ENV_World`, the `ENV_Mood` collection (sun or moon, fog box, accent lights) and, for moods, `ENV_Grade` (a compositor tree). Your objects are untouched, and re-running replaces everything it made. It returns the key light's strength, color and elevation, the exposure, and any warnings.

## How it stays physically right
- **Sky**: `ShaderNodeTexSky` `MULTIPLE_SCATTERING` (5.0+; `SINGLE_SCATTERING` is the legacy "Nishita") with `sun_disc=False` (5.3: an enabled sun disc also **lights** the scene, adding a second sun on top of the lamp). A **Sun lamp** is the sun, because it gives sharp shadows in both engines. The lamp's color and its strength relative to the sky come from a table **measured from Blender 5.2's own sky model** (re-checked on 5.3: within 0.1%) at each elevation (sunset sun ≈ `[1.0, 0.22, 0]`, noon ≈ `[1.0, 0.86, 0.68]`). That keeps the sky and the sun consistent.
- **Scale**: noon gives a sun of ≈ 4 W/m² with a grey card at 0.18 under AgX at exposure 0.
- **Exposure balance**: each preset meters a grey card between the ground and a wall facing the sun, then scales the *environment* lights so the card lands at the preset's brightness (noon 1.0, golden 0.85, sunset 0.7, blue hour 0.35, night 0.2, moonless 0.1). Your practical lights keep their usual wattage and read correctly against it.
- **Physical alternative**: `--use-exposure` puts the difference in `view_settings.exposure` instead. The result returns `practical_scale`: multiply your lamp wattages by it to keep the same look.
- **Night**: the moon is a Sun lamp at 0.3 W/m² before scaling (35°, cool `[0.72, 0.82, 1.0]`; moonlight is physically ~4100 K, and it reads blue because of the Purkinje shift). The night dome is a zenith gradient, a city glow at the horizon (sodium orange; magenta for cyberpunk), and stars visible to camera rays only.
- **Fog**: a box volume around the scene and the camera. Density = **3.912 / visibility** (Koschmieder: visibility in meters → extinction per meter). Add `--fog-height` for an exponential ground fog. Exposure compensates for light lost in fog by up to 4 EV, so fog stays dense instead of just dark. The background seen by the camera is blended toward the fog color.

## Fog and volumetrics
| Look | `--fog-visibility` (m) |
|---|---|
| Clear air / distant haze | 5000–20000 |
| Haze, desert dust | 1000–3000 |
| Mist | 500–1000 |
| Fog | 100–500 |
| Dense fog, horror | 20–60 |
| Underwater (clear → murky) | 30 → 8 |
- **God rays** need four things: a strong key (sun/spot), occluders (windows, trees, a gobo), forward scattering (`--fog-anisotropy 0.6–0.85`), and EEVEE `use_volumetric_shadows` (the script turns it on).
- **Cycles 5.x** renders volumes with **null scattering** by default (unbiased, no step size). `scene.cycles.volume_biased=True` brings back ray marching (`volume_step_rate`). Height fog is a heterogeneous volume and is noisier, so give it more samples or denoise.
- **EEVEE** volumes are froxels: `volumetric_tile_size` 4 → 2 for detail, and `volumetric_end` must cover the fog (the script sets it). Very dense fog close to the camera bands, so prefer Cycles for it.
- Cheap distant haze without volumes: the Mist pass (`view_layer.use_pass_mist`, `world.mist_settings.start/depth`) mixed in the compositor.
- Deeper detail is in [references/fog-volumetrics.md](references/fog-volumetrics.md).

## Rules
- Decide the light direction first (side/back), then the time. Low sun (golden, sunset) = long shadows and warm key against a cool sky fill, which is the most flattering combination.
- Night is not "a blue tint": keep **contrast** (hard moon shadows, pools of warm practicals, dark silhouettes), lower saturation, and add practical sources. See [references/night-and-moods.md](references/night-and-moods.md).
- Practicals use real color temperatures (`light.use_temperature=True`, `light.temperature`): sodium 2000 K, tungsten 2700 K, warm LED 3000 K, neutral LED 4000 K, neon as emissive tubes. Watts and conversions are in [references/light-values.md](references/light-values.md).
- Keep the view transform AgX (the script sets it, along with a mood look like `AgX - Punchy`). `--keep-view` preserves yours.
- Verify every mood with a render, not the viewport: fog, stars and bloom only show in rendered output. Use `blender-rendering` `render_batch.py --preset preview`.

## Gotchas
- Below the horizon the sky texture shows a dark "ground". Extend the ground plane or terrain to the horizon, or keep the horizon out of frame.
- The bloom/glare threshold is **scene-linear, before** the view exposure. With `--use-exposure` the script scales the threshold for you.
- The script won't overwrite a compositor tree that isn't `ENV_Grade`; it reports that instead.
- `SunLight.use_nodes` and light node trees are deprecated in 5.x (removal planned for 6.0). Use light color and `temperature` instead.
- The sky texture's `sun_direction` only applies to the legacy Preetham/Hosek models. `sun_rotation` 0 places the sun toward +Y and 90° toward +X (measured).
- Changing the render engine doesn't need a re-run. The script sets both the EEVEE and Cycles volume settings.




# blender-time-of-day — reference: fog-volumetrics.md

> Source file: `sources/blender/blender-skills/skills/blender-time-of-day/references/fog-volumetrics.md`


# Fog and volumetrics (5.2)

## Density from visibility
Meteorological visibility V (m) is where contrast drops to 2%. Extinction σ = 3.912 / V (Koschmieder), in units of 1/m (Blender units = meters). For Principled Volume with a white `Color`, `Density` ≈ σ.

| V (m) | σ (Density) | Look |
|---|---|---|
| 10000 | 0.0004 | clear air, distant mountains fade |
| 2000 | 0.002 | haze |
| 500 | 0.008 | mist |
| 150 | 0.026 | fog |
| 40 | 0.098 | dense fog |
| 15 | 0.26 | can't see across the street |

**Height fog**: `density(z) = σ · exp(−(z − ground) / H)`, H = 1–3 m (ground fog) or 5–20 m (valley/city). `scene_mood.py --fog-height H` builds it with Geometry Position → Math nodes.

## Phase function (forward scattering = glow around lights and god rays)
- Principled Volume `Anisotropy` 0.5–0.7 for fog and haze, 0.85 for water. 0 = isotropic, a flat look.
- Volume Scatter in 5.x has `phase`: `HENYEY_GREENSTEIN`, `FOURNIER_FORAND`, `DRAINE`, `RAYLEIGH`, `MIE`. `MIE` + `Diameter` (µm; fog droplets ~10–20) is the most physical choice for fog in Cycles. `RAYLEIGH` suits clear-air blue scattering. Principled Volume `Anisotropy` is the safe choice when a file must render in both engines.

## Cycles
- 5.0+: **null scattering** is the default (unbiased, handles mixed dense/thin volumes, no step size). `cycles.volume_biased = True` restores ray marching (`volume_step_rate`, `volume_max_steps`), which is sometimes faster for simple homogeneous fog.
- `cycles.volume_bounces` 0 = single scattering (fast, darker). 1–2 for dense, bright fog.
- Noise: volumes converge slowly. Use 256+ spp with adaptive sampling, the OIDN denoiser, and a **separate fog pass**: put the fog box in its own view layer, set the other objects to holdout, and composite. Fog denoises much better alone.
- `use_volume_guiding` (path guiding, CPU) helps dense lit fog.

## EEVEE (5.x)
- Froxel grid: `eevee.volumetric_tile_size` "2"/"4"/"8", `volumetric_samples` 64–128, and `volumetric_start/end`: the range must enclose the fog, and a tight range gives more precision.
- `use_volumetric_shadows` (+ `volumetric_shadow_samples`) is required for god rays.
- `volumetric_ray_depth` (accurate volume intersection) raises the count of overlapping volume surfaces you can stack before artifacts appear.
- World volumes are infinite in EEVEE; use a box for local fog. Thin slabs and very dense fog band, so use cards or Cycles for those.

## God rays checklist
Strong directional key → occluder with gaps (window frame, trees, slatted blinds) → fog σ 0.01–0.05 with anisotropy 0.6–0.8 → camera looking toward the light. Cycles gives crisp shafts. In EEVEE, enable volumetric shadows and use tile size 2.

## Cheap alternatives
- **Mist pass**: `view_layer.use_pass_mist`, `world.mist_settings` (`start`, `depth`, `falloff`). Mix the fog color in the compositor using the mist as the factor. No volume cost, but no light shafts.
- **Fog cards**: camera-facing planes with a soft alpha-noise emission/transparent material, for background layers. They intersect geometry visibly, so keep them clear of objects.




# blender-time-of-day — reference: light-values.md

> Source file: `sources/blender/blender-skills/skills/blender-time-of-day/references/light-values.md`


# Light values (measured in Blender 5.2.2)

## Sun by elevation (Multiple Scattering sky, altitude 100 m, default air/aerosol/ozone)
Sun color = normalized direct-normal irradiance. "Sun W/m²" is the lamp strength `scene_mood.py` uses before exposure balancing (sky strength 0.0285). "Sky share" = sky irradiance on a horizontal plane ÷ direct irradiance on a horizontal plane.

| Elevation | Name | Sun color (RGB) | Sun W/m² | Sky share |
|---|---|---|---|---|
| 60° | noon | 1.00 0.86 0.68 | 4.0 | 0.12 |
| 35° | afternoon | 1.00 0.83 0.61 | 3.7 | 0.16 |
| 20° | morning | 1.00 0.78 0.49 | 3.2 | 0.26 |
| 6° | golden | 1.00 0.55 0.16 | 1.4 | 0.98 |
| 1° | sunrise/sunset | 1.00 0.22 0.00 | 0.19 | 17 |
| −4° | blue hour | (no direct sun) | 0 | sky only, strongly blue |
| < −12° | night | (sky ≈ black) | 0 | use the night dome + moon |

The sky goes from dominating at the horizon to about 12% of the light at noon. This is why golden hour shadows are blue and noon shadows are deep.

## Lamp units (measured: white Lambert plane, Cycles)
| Lamp | Irradiance at distance r |
|---|---|
| Sun, strength S | E = S (W/m²) |
| Point / spot, power P | E = P / (4π r²) |
| Area (small, on axis), power P | E = P / (π r²) |
A grey card reads 0.18 when E ≈ π (≈ 3.14) at exposure 0.

## Color temperature of real sources
| Source | Kelvin |
|---|---|
| Candle / fire | 1800–1900 |
| High-pressure sodium street lamp | 2000–2200 |
| Tungsten bulb | 2700 |
| Warm LED / halogen | 3000 |
| Neutral LED street lamp / fluorescent | 4000–4500 |
| Moonlight (physical) | ~4100 (render it cooler: Purkinje shift) |
| Noon sun | 5500–5800 |
| Overcast sky | 6500–7500 |
| Blue-hour sky | 9000–12000 |
In 5.x: `light.use_temperature = True; light.temperature = 2700`. `light.color` still multiplies the temperature color.

## Practical wattages (exposure 0, the scene_mood balance)
| Source | Blender light |
|---|---|
| Table lamp / 60 W bulb | point 30–60 W, radius 0.05 m |
| Street lamp | spot 200–600 W, 2000–4000 K, spot size 100–140° |
| Window glow (interior lit) | area light in the window or emission 2–10 |
| Neon tube | emission strength 5–30 on a tube mesh + a weak area light for the spill |
| Car headlight | spot 300–800 W, blend 0.3, 5000 K |
With `--use-exposure`, multiply by the returned `practical_scale`.

## Sky texture parameters
- `altitude` (m): higher = darker, bluer sky with less haze. `air_density` scales Rayleigh (blue). `aerosol_density` scales Mie (haze, whiter sky, a bigger glow around the sun). `ozone_density` deepens twilight blue.
- Hazy or polluted day: `aerosol_density` 2–5. Crisp mountain air: `altitude` 2000+, `aerosol_density` 0.3.
- Both scattering models are very bright by default (physical units), so keep them balanced with a sun lamp or exposure. Never crank the strength to 1 and leave it.




# blender-time-of-day — reference: night-and-moods.md

> Source file: `sources/blender/blender-skills/skills/blender-time-of-day/references/night-and-moods.md`


# Night, blue hour and stylized moods

## Night that reads as night
1. **Contrast, not darkness**: one hard key (moon, high sun lamp angle ≈ 0.5°, crisp shadows) plus pools of warm practicals, with backgrounds falling to silhouette. A uniformly dim, blue image reads as underexposed day.
2. **Color split**: cool ambient/moon (`[0.72, 0.82, 1.0]` or 7000–9000 K) against warm practicals (2000–3000 K). The complementary contrast sells it.
3. **Lower saturation**: compositor Hue/Saturation 0.7–0.85. The eye loses color vision at night (Purkinje shift).
4. **Night sky**: night HDRIs often contain light pollution that ruins rural scenes, so use the procedural dome (`--city-glow 0` for wilderness). The moon disc is not rendered: put a textured plane far away, or use an HDRI with a moon, if it must be visible.
5. **Practicals first in a moonless scene**: windows, street lamps and signs carry the image. Add a little fog (`--fog-visibility 200–500`) so lights bloom and cast visible cones.
6. **Camera**: a real night exposure means a longer shutter (more motion blur), a wider aperture (shallower depth of field) and grain. Keep `render.motion_blur_shutter` at 0.5 or above for moving elements.
7. **Workflow**: turn lights on one at a time. A night scene with ten lights often works with three. Use light groups / light linking (`blender-lighting-lookdev`) to balance them without moving them.

## Blue hour (sun 4–6° below the horizon)
- Sky-only lighting: soft and deep blue, with no shadows. The best moment is when the practicals balance the sky, not overpower it: the script's balance keeps 50 W lamps visible but not blown out.
- Windows and street lights on, a warm/cool split, a long exposure look (smooth water, light trails).

## Golden hour / sunset
- Sun 0–8°: warm key (measured `[1, 0.55, 0.16]` at 6°), long shadows, blue shadow fill from the sky.
- Backlight or rim the subject and let the sun flare (compositor Glare `Fog Glow` or `Streaks`, threshold 1).
- Haze adds depth: `--fog-visibility 2000–5000` with `--fog-color 1 0.85 0.7`.

## Moods (`--mood`)
| Mood | Time and key | Atmosphere | Grade |
|---|---|---|---|
| cyberpunk | moonless; magenta + cyan area rim pair | fog 150 m, 10 m height, magenta city glow | AgX - Punchy, bloom 0.6, saturation 1.1 |
| horror | night; low moon 12°, sickly cyan | fog 35 m hugging the ground (1.5 m) | AgX - High Contrast, saturation 0.55, darker |
| underwater | sun 70° through water | uniform volume 30 m, teal scatter, absorption tint | AgX - Base Contrast, saturation 0.9 |
| desert | sun 45°, hot | warm haze 3000 m | AgX - Medium High Contrast, warm white point |

### Finishing each mood
- **cyberpunk**: wet streets are half the look (`blender-weather-fx` `surface_weather.py --wetness 0.7 --puddles 0.5`). Add emissive neon signs (strength 10–30) with light-linked spill, and rain for drama.
- **horror**: one motivated source (a flickering bulb: keyframe the energy with noise), deep vignettes, fog between the camera and the subject, a desaturated green-cyan cast. Hide the threat in silhouette.
- **underwater**: caustics need either a gobo/projected texture or Cycles caustics, which are slow. The fast fake is an animated Voronoi caustic pattern (W or Mapping driven by `frame`) added as brightness in the ground's shader, or on a gobo plane in front of a spot light. Add floating particles (`precipitation.py --type dust`), god rays from the surface (anisotropy 0.85), and blur the background.
- **desert**: high sun, short shadows, bleached highlights. Add a heat shimmer in comp (`CompositorNodeDisplace` driven by a small animated noise) and dust particles in the air. Use high albedo sand (0.4–0.6 sRGB).

## Grade order (compositor, 5.x API: options are input sockets)
Render Layers → Glare (`Type` "Bloom" / "Fog Glow", `Threshold` 1, `Strength`) → Color Balance (`Type` "White Point", `Input Temperature`) → Hue/Saturation → (Lens Distortion `Dispersion` 0.01–0.03 for a stylized look) → Group Output. `scene.compositing_node_group` holds the tree.




# blender-video-editing

> Source file: `sources/blender/blender-skills/skills/blender-video-editing/SKILL.md`


---
name: blender-video-editing
description: Video in Blender 5.3 - Video Sequencer edits from Python (clips, image sequences, crossfades, titles, music fades, proxies, color management, H.264/AAC output) and motion tracking (feature detection, camera solve, scene orientation, tripod and plane tracking, stabilization) for VFX shots. Use to cut renders/footage together or match-move a camera.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Video editing and tracking

The execution model is in `blender-core`. Rendering the 3D shots and the compositor (5.0 API) are in `blender-rendering`.

## One call each
```
scripts/vse_edit.py -- --clips //renders/sh010/ //renders/sh020/ //logo.png --crossfade 12 --title "Project" --audio //music.wav --out //edit.mp4 --render
scripts/vse_edit.py -- --clips a.mp4 b.mp4 c.mp4 --crossfade 0 --fps 24 --out //review/f_#### --render   # hard cuts to PNG
```
```python
import track_camera; print(track_camera.run(clip="C:/shots/sh010.mp4", focal=35, sensor=36))  # live/MCP only
```

## vse_edit.py
- Builds into its own `Edit` scene (`--scene`), so 3D scenes stay untouched. Clips go on alternating channels 1/2, crossfades (`CROSS`) on 3, the title on 4, clip audio on 6/7 (movies get their sound strip), and music on 8 (trimmed to the edit with a `--audio-fade` volume fade-out).
- A clip may be a movie, a still (`--still-seconds`), a folder of frames, or a `####` pattern. Each crossfade overlaps the previous clip by `--crossfade` frames, so the edit gets shorter by that much per cut. Re-running replaces the previous edit.
- Sets **view transform Standard**: footage must pass through untouched (measured: AgX turned pure red into 0.86/0.23/0.13). Grade on purpose with strip modifiers instead.
- Output: `.mp4/.mov/.mkv` = H.264 (CRF high, preset good) + AAC 192k stereo. Any other path = PNG frames. 5.0+ needs `image_settings.media_type = "VIDEO"` **before** `file_format = "FFMPEG"`. It reports the file size, and the test decodes it back (frame count, size).

## Editing rules pros follow
- **Match the frame rate first** (`--fps` = the footage/render rate). Mixed rates drift audio. Re-render or retime (`SPEED` effect) instead.
- Heavy footage: build proxies (`strip.use_proxy = True`, 25/50%, `sequencer.rebuild_proxy`). 5.2 builds only proxies (no `.blen_tc` timecode files anymore).
- Per-strip color: `strip.colorspace_settings.name` (sRGB for 8-bit video, Linear Rec.709 for EXR renders). A dedicated edit scene keeps 3D color settings out of the edit.
- 5.2 API: `strips.new_movie(..., stream=N)` / `new_sound(stream=N)` pick a stream from multi-track files. `strip.connections` lists connected strips. New effect type `COMPOSITOR` (a node-tree effect). Text strips have Subtitles / Main Title / Corner Title presets in the UI. Timing uses `left_handle`/`right_handle`/`duration` (5.1 names). Strip keyframes live on the **scene's** action.
- 5.3: overlap mode `EXPAND` → `RIPPLE` (`tool_settings.sequencer_tool_settings.overlap_mode`). Strips are no longer clamped to their content by default (`preferences.edit.clamp_strips_by_default`). Scene strips follow their scene's frame range. OpenTimelineIO: `wm.otio_import` / `wm.otio_export`.

## Motion tracking (track_camera.py, live session)
- The Clip Editor operators need a window, so this borrows the largest area, runs, and restores it. In `-b` it raises. It detects features at the first and last frame, tracks both ways, deletes tracks shorter than `min_frames`, solves (auto keyframes, refines focal only if unknown), deletes tracks above `max_error` px and re-solves, then runs `setup_tracking_scene` (camera + Camera Solver constraint, background footage, frame range).
- Measured on a synthetic 40-frame dolly at 960×540: 56 tracks, **0.19 px** solve error, 35 mm focal kept exactly. Quality bar: < 0.3 px great, < 0.5 good, > 1 px slides.
- Give `focal`/`sensor` whenever known. The solver is far more stable than when refining the focal. Set the sensor before the focal (focal is stored in px).
- Nodal pans (camera only rotates): `tripod=True`. A normal solve fails without parallax.
- Orient the scene after solving (UI, Clip Editor context): select 3 floor tracks → `clip.set_plane(plane="FLOOR")`, 1 track → `clip.set_origin()`, 2 tracks a known distance apart → `clip.set_scale(distance=…)`. Otherwise scale and up are arbitrary.
- Other jobs: screen/sign replacement → `clip.create_plane_track()` on 4+ tracks of a planar surface. Shaky footage → 2D stabilization (`tracking.stabilization.use_2d_stabilization`, add tracks). Points for modeling → `clip.bundles_to_mesh()`.

## Shooting/footage tips that make solves work
Fast shutter (little motion blur), real parallax (move the camera, don't just pan), textured static surfaces at several depths, no rolling-shutter whip pans, and a lens grid shot to calibrate distortion when using wide lenses.

## Gotchas
- `bpy.ops.render.render(animation=True)` renders the sequencer only when `scene.render.use_sequencer` is on and the strips are in the **scene being rendered**. The script renders its own edit scene.
- Removing a clip also removes its effect strips. Collect names before deleting in loops.
- Image sequences must be contiguous. Missing frames show as black.




# blender-weather-fx

> Source file: `sources/blender/blender-skills/skills/blender-weather-fx/SKILL.md`


---
name: blender-weather-fx
description: Weather effects in Blender 5.3 - looping Geometry Nodes rain, snow, dust, ash and embers with ground hits and splashes, wet surfaces, puddles with animated ripples, wall streaks, snow cover (shader + real snow geometry), storm lightning with multi-stroke flashes and bolts, engine-ready weather masks. Use for rain, storm, snow, wet street, puddle, dust or ember scenes.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Weather FX

The execution model is in `blender-core`. Sky, sun/moon, fog and mood come from `blender-time-of-day`, so run `scene_mood.py` first, then add weather. Rendering settings are in `blender-rendering`.

## One call each
```
scripts/precipitation.py -- --type rain --intensity heavy --ground Street Roofs --wind 2 0
scripts/surface_weather.py -- --objects Street Car Walls --wetness 0.7 --puddles 0.4 --ripples 1 --streaks 0.5
scripts/lightning.py -- --flashes 2 --strokes 3
scripts/precipitation.py -- --type snow --intensity moderate --ground Terrain
scripts/surface_weather.py -- --objects Terrain Roofs --snow 0.8 --snow-depth 0.06
scripts/surface_weather.py -- --objects Street Car Walls --remove     # exact restore
```
A rainy night: `scene_mood.py --time night --fog-visibility 250` → rain → wetness + puddles → lightning. Rain and puddles at night are what sell a wet scene: wet surfaces reflect every practical light.

## precipitation.py (rain, snow, dust, ash, embers)
- Builds a GN modifier on `ENV_Weather_<Type>`. Its box covers what the camera sees across the frame range: world-fixed, so moving cameras don't drag the rain. With no camera, it covers a 18 m box. The floor is the lowest top of `--ground`.
- **Seamless loop with no simulation**: each particle lives N whole times per loop (`Lives`), so the last frame + 1 equals the first frame exactly. It renders any frame on its own and works headless.
- **Real speeds**: rain 7 m/s (9 at heavy/storm), snow 1, ash 0.6, dust 0.15, embers rise at 1.5, combined with `--wind X Y` (m/s).
- **Ground**: a raycast against the `--ground` objects stops particles at the first hit (roofs, awnings, streets). Rain spawns splash crowns lasting 80 ms at each hit, aligned to the surface normal.
- **Streaks, not motion blur**: rain is a 3-sided streak of length = speed × ½ frame (a 180° shutter), aligned to the travel direction. Motion blur off is cheaper and looks the same.
- Particles closer than 1.5 m to the camera are hidden (`Near Clear`), because huge blobs ruin shots. The viewport shows 10% (`Viewport Fraction`), renders show 100%.
- Density per intensity (particles/m³): rain 5/15/40/80, snow 10/30/80/160. Override with `--density`. The count is capped by `--max-count` (400k), and the result warns when it caps.
- All values remain modifier inputs (Count, Speed, Wind, Lives, Particle Size, Streak Length, Sway, Ground, Splash...), so tweak them there instead of re-running.

## surface_weather.py (wet, puddles, ripples, streaks, snow)
- Puts one `ENV_Weather` shader group in front of each Principled BSDF and records the originals on the material. `--remove` restores links and values exactly.
- **Wet** (Lagarde model): porous albedo darkens (up to 55% × `--porosity`), roughness drops, and a water film is added as **Coat**. Use porosity 0.6–0.9 for asphalt, concrete, wood and fabric, and 0.1–0.2 for metal, glass and plastic.
- **Puddles**: domain-warped world-space noise on up-facing faces. Coverage ≈ `--puddles`, feature size `--scale` (m, default 3). Inside a puddle: full coat, mirror coat roughness 0.02, and a flattened base normal, because water fills the cracks.
- **Ripples**: expanding rings, one per ~17 cm cell, driven by a `frame` driver (a simple expression, so it works without auto-run scripts). They only show inside puddles.
- **Streaks**: vertical noise on walls adds coat runs.
- **Snow**: up-facing coverage with a noisy edge, albedo 0.9, roughness 0.6 and a fine bump. `--snow-depth` adds real thickness with the `ENV_SnowCover` GN modifier: up-facing faces are subdivided and extruded upward by a noise height that is never zero, so there's no z-fighting. It uses the `ENV_M_Snow` material with subsurface.
- `--vertex-mask` writes the `ENV_Weather` color attribute (R puddles, G snow, B walls) for engine shaders.

## lightning.py
- A strike is 3 return strokes ~50 ms apart (at least 2 frames apart, so the flicker reads at 24 fps), each a peak followed by a 2-frame decay. `--strokes`, `--flashes` or `--frames` set the timing. The flash is a cool `ENV_Storm_Flash` sun (12° soft) keyed against the scene's key light (×2.5).
- `ENV_Storm_Bolt` is a branching emissive curve (midpoint displacement plus 4 branches), keyed with the flash. By default it is 300 m away, in frame and off-center. The world background strength flashes too (`--no-sky` to skip).
- Keys use LINEAR interpolation (flashes must snap, not ease).

## Rules
- **Rain is visible only when backlit or side-lit** against a darker background: put a practical or bright sky behind it. Front-lit rain disappears.
- Combine layers: fog (atmosphere) + rain streaks (mid) + splashes/ripples (ground) + wet reflections. Any one alone looks fake.
- Real scale is mandatory: speeds, densities and puddle sizes are in meters (`blender-scene-setup`).
- Check with a render at the final resolution. Rain density and streak visibility don't show in the viewport (10% count, no fog).
- Run `blender-asset-qa` on the snow geometry if the asset will be exported.

## Games and real-time
Weather is an engine system (Unreal Niagara, Unity VFX Graph, Roblox ParticleEmitter). From Blender, export the **masks**: the vertex color attribute (`--vertex-mask`) or baked textures (`blender-texture-baking` self-bake of the wet material), plus snow cover meshes. Details are in [references/realtime-engines.md](references/realtime-engines.md). Physical values and the look library are in [references/weather-values.md](references/weather-values.md).

## Gotchas
- GN particles are instances, so `object.data` stays empty. Read results through the evaluated depsgraph (`depsgraph.object_instances`).
- Background (`-b`) evaluation counts as the viewport for the `Is Viewport` node, so a headless test sees 10% of the count. Renders get 100%.
- Ground objects are linked into the `ENV_Weather_<Type>_Ground` collection (linked, not moved).
- `surface_weather` changes shared materials: every object using that material gets wet. Duplicate materials first to limit it.
- Coat appears in both engines. EEVEE needs raytracing on (`eevee.use_raytracing`) for good puddle reflections.




# blender-weather-fx — reference: realtime-engines.md

> Source file: `sources/blender/blender-skills/skills/blender-weather-fx/references/realtime-engines.md`


# Weather for games and real-time

In engines, weather is a runtime system: particles, post-processing and material parameters. Blender's job is to deliver **meshes and masks** that the engine shaders read. Never export rain or snow instances as geometry.

## What to export from Blender
| Asset | How |
|---|---|
| Wetness/puddle/snow mask per vertex | `surface_weather.py --vertex-mask` → color attribute `ENV_Weather` (R puddles, G snow, B walls). Make it the active color attribute (`mesh.color_attributes.active_color_name = "ENV_Weather"`) |
| Mask textures | bake the wet material with `blender-texture-baking` (self-bake: basecolor/roughness), or bake the mask into a channel of a packed texture |
| Snow cover mesh | apply `ENV_SnowCover` (or export it as a separate LOD-able mesh), then `blender-asset-qa` + `blender-game-optimization` |
| Puddle decals | planes with a water material, slightly above the ground (≥ 2 mm, never coplanar: z-fighting) |
| Rain splash / ripple flipbooks | render a top-down ripple with `surface_weather` on a plane (orthographic camera), then pack the frames into an atlas |

Exporter flags (5.2): glTF `export_vertex_color="ACTIVE"` (or `"NAME"` + `export_vertex_color_name="ENV_Weather"`); FBX `colors_type="LINEAR"` for masks (sRGB would gamma-shift the values) with `prioritize_active_color=True`.

## Engine side (what reads the masks)
- **Unreal**: a wetness material function (darken albedo, lower roughness, puddle normal flatten), driven by a Material Parameter Collection `Wetness` × vertex color R. Rain = Niagara GPU sprites with depth-buffer collision, plus ripple decals.
- **Unity (URP/HDRP)**: a Shader Graph wet layer using vertex color, or HDRP decals for puddles. Rain = VFX Graph (GPU) with depth collision. Snow = a vertex color G blend to a snow layer.
- **Godot 4**: a ShaderMaterial reading `COLOR`, with GPUParticles3D + a particle collision heightfield.
- **Roblox**: no custom shaders. Use MaterialVariant / SurfaceAppearance swaps for wet and snowy versions, ParticleEmitter (`Speed`, `Acceleration`, `Drag`) for rain and snow, and Atmosphere (`Density`, `Haze`, `Glare`) for fog. Keep particle `Rate` low on mobile.

## Budgets
- Rain on mobile: around a few hundred camera-attached sprites. PC/console: thousands of GPU particles. Never use per-drop geometry.
- Masks: vertex colors cost nothing extra if the mesh already has colors. A mask texture shares an existing packed channel (for example the A of ORM).
- Fog: engine height fog (Unreal Exponential Height Fog, Unity Fog, Roblox Atmosphere). Match its density to `scene_mood` visibility: extinction ≈ 3.912 / visibility (m).




# blender-weather-fx — reference: weather-values.md

> Source file: `sources/blender/blender-skills/skills/blender-weather-fx/references/weather-values.md`


# Weather values and look library

## Rain
| Quantity | Value |
|---|---|
| Terminal velocity by drop diameter | 0.5 mm ≈ 2 m/s · 1 mm ≈ 4 · 2 mm ≈ 6.5 · 5 mm ≈ 9 m/s (Gunn & Kinzer) |
| Rain rate classes | light < 2.5 mm/h · moderate 2.5–7.6 · heavy > 7.6 (AMS) |
| On camera | a streak = speed × exposure time: 7 m/s × 1/48 s ≈ 15 cm at 24 fps with a 180° shutter |
| Splash | crown 2–4 cm, lives ~50–100 ms; secondary droplets bounce 5–10 cm |
| Water | IOR 1.33, roughness 0–0.05 still, 0.05–0.15 rippled |
- Visible density is far lower than physical density (thousands of tiny drops per m³). `precipitation.py` uses 5–80/m³ of *visible* streaks; storms read better with fog and wind than with more particles.
- Wind tilts the rain: 2–5 m/s for a slant, 10+ for a storm. Gusts: keyframe the modifier's `Wind` input.
- Rain is lit by what's behind it. Rim and backlight it (street lamps, headlights, a bright sky). Against a bright sky it reads dark; against a dark background it reads bright.

## Wet surfaces (after Lagarde, "Water drop" series)
- Porous materials (asphalt, concrete, brick, wood, fabric) darken by 20–50% as water fills the pores. Non-porous ones (metal, glass, plastic, car paint) don't darken, they only gain a water film.
- Wet roughness drops sharply. Puddles are mirrors (water film ≈ 0.02) and hide the underlying normal detail (`surface_weather.py` flattens the base normal under puddles).
- Puddles collect in low, flat areas: up-facing faces and cavities. To place them yourself, paint a vertex color or mask and feed it to the group's `Puddles` input.
- Drying edges: a thin darker rim around puddles (the wet halo) sells it. Widen the mask edge if needed.

## Snow
| Quantity | Value |
|---|---|
| Fall speed | flakes 0.5–1.5 m/s, graupel 1–3 m/s |
| Flake size | 2–10 mm (big wet flakes up to 2–5 cm in calm air) |
| Albedo | fresh 0.8–0.9 · old/settled 0.6–0.8 · melting/dirty 0.4–0.6 |
| Look | strong subsurface (blue-shifted radius), roughness 0.5–0.7, sparkle = tiny glossy flakes |
- Snow settles on surfaces facing up, thins at edges, and is absent under overhangs. The shader handles facing; occlusion needs a painted mask or a raycast/AO bake.
- Real thickness (`--snow-depth`) matters on roofs, ledges and the ground. Thin dustings stay shader-only.

## Dust, ash, embers
- Dust: tiny (0.5–1 mm), slow, floating (sway). Visible only in beams of light, so pair it with fog + god rays.
- Ash: flat flakes, slow tumbling fall, dark grey; post-fire or volcanic mood.
- Embers: emissive orange (strength 10–50), rising and swaying, short-lived. Pair with bloom (`scene_mood.py` grade) and a warm point light near the fire.

## Lightning
- A flash is 3–4 return strokes ~40–60 ms apart, 0.2–0.5 s total; the bolt channel shows a bright core with glow.
- Cloud-to-ground bolts start at the cloud base (1–3 km up). Branches fork downward.
- The flash lights the scene from the strike direction with cool white light (≈ 8000 K), stronger than the moon.
- Use 1–3 flashes per shot. Constant flashing reads as a strobe, not a storm.




# blender-workflow-recipes

> Source file: `sources/blender/blender-skills/skills/blender-workflow-recipes/SKILL.md`


---
name: blender-workflow-recipes
description: End-to-end Blender 5.3 playbooks chaining the blender-* skills with QA gates - game props (mid-poly, high-to-low), game characters (sculpt/AI mesh to rigged, animated export), Roblox props/accessories/avatars, AI or downloaded asset cleanup, procedural environments, web/AR assets, product turntables, mood/weather shots (night, rain, snow, fog). Use for complete multi-stage asset requests.
license: MIT
metadata:
  author: blender-agent-skills
  version: "1.2.0"
---

# Workflow Recipes

`S` = the skills folder. Every `.py` runs headless via `python S/blender-core/scripts/run_in_blender.py --blend F.blend S/<skill>/scripts/<x>.py -- ...`, or live via MCP import + `run()` (see `blender-core`). **Gate** = stop and fix before continuing. Save after every stage (`--save`).

## 1. Game prop, mid-poly (fast, no bake)
1. Blockout at real scale (`blender-hardsurface-modeling`). Gate: `ob.dimensions` vs reference.
2. UV the blockout **before** beveling (the Bevel/Boolean modifiers carry UVs): `uv_pack.py --objects SM_X --method seams --seams-from-sharp 60` → `texel_density.py --res 2048 --set 512`
3. `apply_stack.py --objects SM_X --preset midpoly [--cutters ...]` (keep it live; `--apply --triangulate` only on the export copy)
4. Materials: `build_pbr_material.py --preset ...` or tiling/trim textures.
5. Gate: `qa_check.py --objects SM_X --profile game` passes, plus `look` (angles, material + wireframe).
6. `mesh_stats.py --budget <platform>` → `make_lods.py --objects SM_X --rename`
7. `export_asset.py --preset <engine> --objects SM_X_LOD0 SM_X_LOD1 ...` Gate: re-import dims / GLB summary.

## 2. Game prop, high → low baked (hero quality)
1. High poly: hardsurface `--preset subd` or sculpt (`sculpt_ops.py`), named `X_high`.
2. Low: `auto_retopo.py --objects X_high --tris N --method planar|decimate|quadriflow`, or manual. Rename it `SM_X`.
3. `uv_pack.py --objects SM_X --method seams --seams-from-sharp 60 --margin-px 16`
4. Gate: `qa_check.py` on `SM_X` (game) **and** `X_high` (render profile, no inverted parts).
5. `bake_maps.py --low SM_X --high X_high --maps normal ao curvature id --pack-orm [--directx for Unreal]`
6. `build_pbr_material.py --name M_X --textures //textures --objects SM_X`. Wear/grime: `smart_material.py --curvature-map //textures/T_X_CURV.png --ao-map //textures/T_X_AO.png --wear 0.4 --grime 0.4`, then self-bake (`bake_maps.py --low SM_X --maps basecolor roughness metallic`) (`blender-texturing`).
7. Gate: `look` in material shading (no seams/waviness), then steps 6–7 of recipe 1.

## 3. Game character (sculpt or AI mesh → animated export)
1. Source mesh (sculpt / `generate_3d` / scan) at real height, facing -Y, feet on Z=0. Run `qa_check.py --profile render`.
2. `auto_retopo.py --method quadriflow --tris 20000` (or manual retopo for heroes, keeping the edge flow rules). `uv_pack.py --method min_stretch`.
3. `bake_maps.py --low Body --high Body_src --maps normal ao basecolor` (basecolor via emission override if the source has colors/materials).
4. `rigify_build.py --add basic_human --fit Body` → place joints (look xray) → `--metarig META_Body --generate`
5. `bind_mesh.py --armature RIG_Body --meshes Body` → `stress_poses.py --armature RIG_Body` → `look(mode="frames")`. Gate: no collapse at the elbows/knees/shoulders. Fix weights.
6. `rigify_build.py --rig RIG_Body --game-skeleton` → `rig_check.py --armature GAME_RIG_Body --profile unity|unreal`
6b. Clothes and hair: `garment.py --body Body --group Torso --name Shirt --hide-body --morphs` (`blender-clothing`), `groom.py --surface Head --mask Scalp` → `--cards Hair` for engines (`blender-hair-grooming`). Gate: `garment.py --check` in every stress pose.
7. Animate on RIG_Body, or retarget mocap: `retarget.py --source Mocap --target RIG_Body --show-map` → run (`blender-animation`). Then `bake_action.py --source RIG_Body --target GAME_RIG_Body [--root-motion xy --hips spine]` and `loop_check.py --fix` on cycles.
8. `export_asset.py --preset unity_skeletal|unreal_skeletal --objects GAME_RIG_Body` (meshes are included as children). Gate: GLB/FBX summary shows skins + all clips. Engine scale check.

## 4. Roblox
- **MeshPart prop**: recipe 1 with `--profile roblox` in QA (≤20k tris, watertight, no n-gons, single UV 0–1), separate grayscale maps (no ORM), `export_asset.py --preset roblox` (FBX) or `roblox_gltf`. Textures 1024² (PBR).
- **Rigid accessory**: ≤4k tris, an attachment point empty matching an R15 `_Att` name, `--preset roblox`.
- **Layered clothing**: start from Roblox's official cage templates. Build `<Name>_InnerCage`/`_OuterCage` (never change cage vertex count/order/UVs), skin to R15 bones, ≤4 influences, no weights on Root. Validate in Studio's Accessory Fitting Tool.
- **Avatar body**: 15 `_Geo` parts, R15 skeleton, attachments, outer cages, 10,742 tri budget. Read `blender-export-pipelines/references/roblox.md` first.
- Upload: Studio `AssetService:CreateAssetAsync` for batches.

## 5. Cleaning AI-generated / downloaded assets
1. Import (`import_asset` / `generate_3d` / file). Scale to real size (`world_bounding_box`), origin to the bottom, ground at z=0, `transform_apply`.
2. `scene_audit.py --fix purge scale` → `qa_check.py --profile game`. Typical findings: non-manifold, duplicate verts, inverted islands, floating debris, z-fighting shells.
3. Fix: `make_lods.py --cleanup` (merge/degenerate/loose), recalc normals, delete floating debris (or `remesh` via `sculpt_ops.py` for garbage topology), then `auto_retopo.py --method decimate` to budget.
4. Re-UV if the UVs are fragmented (`uv_pack.py`) and re-bake from the original (`bake_maps.py --high original`).
5. Gate: QA passes + `look`. Never ship generated meshes unreviewed.

## 6. Procedural environment
1. `terrain.py --size 400 --res 513 --type ridged --erosion 30 --material` (or `--heightmap`), then one `scatter.py` layer per biome element (trees by slope/height, rocks aligned, grass masked) (`blender-environment-kits`). Custom scatter logic: `gn_builder.py` (recipes in `blender-geometry-nodes/references/recipes.md`). Modular buildings: `kit_check.py --grid 0.5 --fix` on every kit piece.
2. Assets to scatter: optimized props with LODs (recipe 1). Keep instances (don't realize) for engines that support instancing (`export_gpu_instances`).
3. Gate: `mesh_stats.py` on the evaluated result, plus `look` from the gameplay camera height.

## 7. Web / AR asset
Recipe 1 or 2 with budgets `--budget web` (≤30k tris, 1–2 materials, 2k textures) → `export_asset.py --preset web` (meshopt + WebP) → optional `gltf-transform optimize --texture-compress ktx2`. USDZ for iOS AR: `--preset usd --out x.usdz`. Gate: GLB summary (size < 5 MB) and Khronos PBR Neutral look-dev match.

## 8. Product shot / turntable
1. Materials with measured values (`build_pbr_material.py --preset`), and QA for z-fighting/floating parts (very visible in close-ups).
2. Set the render resolution, then `turntable.py --objects Product --rig studio --backdrop --frames 120 --lens 85`
3. `render_batch.py --preset preview --frames 1` → review → `--preset product --frames 1-120 --format PNG` → encode, or `--format MP4`.
4. Gate: no fireflies or clipped highlights (AgX / Khronos PBR Neutral), and the product sits on the backdrop (contact shadow).

## 9. Mood / weather shot (rainy night, snowy morning, foggy dawn)
1. Scene at real scale with a camera. QA the hero assets first (wet reflections and snow expose z-fighting and gaps).
2. `scene_mood.py --time night --fog-visibility 250` (or `--mood cyberpunk|horror|underwater|desert`). Add practical lights (street, windows, neon) at real color temperatures.
3. Weather: `precipitation.py --type rain --intensity heavy --ground <ground/roofs>` → `surface_weather.py --objects <surfaces> --wetness 0.7 --puddles 0.4 --ripples 1 --streaks 0.5` → `lightning.py --flashes 2`. Snow: `--type snow` + `--snow 0.8 --snow-depth 0.06`.
4. Gate: `render_batch.py --preset preview --frames <mid>,<flash>` at the final aspect ratio. Rain must read (backlit), puddles must reflect a light, the night must keep contrast. Then render the full loop (frame range = the precipitation loop).




# Section B — Additional Blender agent workflows (5)



# blender-mcp-isolated-sessions

> Source file: `sources/blender/blender-agent-skills/blender-mcp-isolated-sessions/SKILL.md`


---
name: blender-mcp-isolated-sessions
description: Start and drive your own session-owned Blender MCP instance on a non-default port without touching an already-running Blender or another agent's session. Use when you need Blender MCP but port 9876 is taken, when multiple agents must use Blender concurrently, when you must not disturb a running GUI scene, or when the user says "spin up your own Blender", "isolated Blender", "second Blender MCP instance", "don't touch the running Blender".
---

# Blender MCP isolated sessions

Own your Blender process. Never borrow, reconfigure, or restart somebody else's.

## The method

1. **Check what's running first.** The Blender MCP addon defaults to port **9876**. If a Blender GUI or another agent's instance is already serving there, that session is off-limits. Multiple isolated instances are fine — each gets its own process, port, and scene.

2. **Spawn a fresh process with factory startup**, passing a bootstrap script:
   ```sh
   blender --factory-startup --python work/start_isolated_blender.py
   ```
   `--factory-startup` guarantees the new process does not inherit the running session's addons, scenes, or preferences — so starting it cannot alter the already-running Blender.

3. **The bootstrap script** (full template in `references/start_isolated_blender.py`):
   - Loads the `blender_mcp` addon **by file path** with `importlib.util.spec_from_file_location` (it is not installed in the factory-startup process's addon path).
   - **Monkey-patches `BlenderMCPServer.start` to a no-op before calling `register()`** — otherwise the addon auto-starts its server on the default port 9876 during registration and collides with the running session. Restore the real `start` immediately after `register()`.
   - Deletes any stale `bpy.types.blendermcp_server` attribute before creating the new server.
   - Creates and starts its own server on the chosen port (e.g. **9877**), sets the scene's `blendermcp_port` property, and sets `blendermcp_server_running = True`.
   - **Tags the scene with ownership custom properties**: `scene["session_owner"] = "<your-task-name>"`, `scene["mcp_port"] = PORT`. Any later session can inspect these before touching the socket.
   - Prints a single ready token, e.g. `SESSION_OWNED_BLENDER_MCP_READY port=9877`. Grep the process output for that token — do not assume readiness from process spawn.

4. **Drive it with a tiny CLI wrapper** (`references/blender_rpc.py`) using the `blender_mcp.server.BlenderConnection` client pointed at your port. Three subcommands cover everything: `scene-info`, `run-script <path>`, `code "<source>"`.

5. **The run-script trick**: send the file's contents through `execute_code` as
   ```python
   exec(compile(open('/abs/path/stage.py', 'r', encoding='utf-8').read(),
                '/abs/path/stage.py', 'exec'), {'__name__': '__main__'})
   ```
   Setting `__name__` to `'__main__'` makes scripts written with `if __name__ == '__main__':` guards run correctly inside the MCP `execute_code` handler, and `compile()` with the real filename keeps tracebacks pointing at your file.

6. **Verify the connection with live queries**, not launch logs: call `get_scene_info` and confirm the returned scene carries your `session_owner`/`mcp_port` tags. An opened Blender window is not proof of an MCP connection.

## LESSONS LEARNED

- The addon's `register()` **auto-starts a server on 9876 as a side effect**. If you load and register it in a second Blender without suppressing that one call, the second instance either steals the port or errors — and you may have just broken the other session's server. Suppress, register, restore, then start your own.
- Custom scene properties survive saves. Tagging `session_owner` and `mcp_port` turned "which Blender is mine?" from guesswork into one scene query.
- `bpy.types.blendermcp_server` can linger from a previous register/unregister cycle; delete it before assigning your own server or Blender raises on re-registration.
- A separate long-running scene build and an interactive review Blender can coexist happily on one workstation — but only if every session owns its ports and files and nothing reaches into another process's scene.

## FAILURE CATALOG

| Symptom | Root cause | Fix |
| --- | --- | --- |
| Second Blender comes up but MCP calls hit the wrong scene | Addon auto-started on 9876 during `register()`; your client connected to the pre-existing session | Monkey-patch `BlenderMCPServer.start` to no-op before `register()`, restore it, then start your own server on your port (see reference) |
| `RuntimeError: Unable to load Blender MCP addon` on factory startup | Addon is in a user `scripts/addons` dir that `--factory-startup` does not load | Load the addon file by absolute path with `importlib.util` instead of relying on addon discovery |
| `register()` raises on re-run in the same process | Stale `bpy.types.blendermcp_server` from the previous cycle | `if hasattr(bpy.types, "blendermcp_server"): del bpy.types.blendermcp_server` before creating the server |
| Script runs via `execute_code` but its main block never fires | MCP executes your source in its own namespace; `__name__` is not `'__main__'` | Wrap with the `exec(compile(...), {'__name__': '__main__'})` run-script trick |
| Client hangs or connects to nothing | Assumed readiness from process spawn; server not yet listening | Wait for the printed `READY port=NNNN` token, then verify with `get_scene_info` and the scene's owner tags |

## BEST PRACTICES

- One task = one process = one port = one output directory. Record all four in your task notes.
- Pick ports deterministically (9876 + task index) and write them into scene custom props and your README.
- Keep every stage of your build runnable through the CLI wrapper so the whole scene rebuilds from the command line; interactive clicking is not reproducible.
- When finished, close only your own process. Leave other sessions exactly as you found them.




# blender-rig-verification

> Source file: `sources/blender/blender-agent-skills/blender-rig-verification/SKILL.md`


---
name: blender-rig-verification
description: Build an analytically-defined, numerically-verified mechanical rig in Blender (constant-arclength folds, rigid linkages, constant-length cables), bake the scripted choreography into an editable shape-key timeline, validate the bake by independent re-render, and ship it as a scroll-driven render-sequence website. Use for product/mechanism visualization, folding devices, exploded views, when you need transforms that reverse exactly, shape-key baking, baked-animation verification, per-frame web label anchors, frame-sequence scroll sites, or when the user says "rig verification", "constant arclength", "bake animation", "scroll-driven render sequence", "frame sequence website".
---

# Blender rig verification (+ render-sequence web delivery)

Scripted choreography as a pure function of normalized time `t` → numeric proof it never stretches, collides, or drifts → baked editable timeline → pixel-verified → shipped as a scroll sequence. Proven on a 376-object folding-device assembly: 101-state sweep, reversibility < 1e-7, bake match < 0.02 mm over 16 sampled frames, independent re-render SSIM **0.999209**.

## The method

1. **Define the mechanism analytically, not with constraints.** All dimensions in illustrative millimeters in helper math; convert to Blender meters at the object boundary. The fold (`references/rig_math.py`):
   - **Constant-arclength centerline**: a flexible band of fixed arc length (5 mm); rigid halves stay tangent to it. `centerline(y, theta)` returns position + tangent angle along the band for fold angle theta (0 = flat, π = closed). Screen/shell vertices map through `fold_point(x,y,z,theta)` — the neutral plane can never stretch because length is imposed by the formula, not simulated.
   - **Rigid hinge linkage**: two links of exactly 5.8 mm meet at the *circle-intersection* of the two anchor points (`sqrt(max(0, L² - (d/2)²))` along the perpendicular bisector). Exact by construction.
   - **Constant-length service cables**: a cubic Bezier with slack loop whose control handle is found by **bisection** (24 iterations on arc length, target 31.5 mm), then resampled at equal arc length. The cable slack varies with theta; the total length cannot.

2. **Choreograph as `apply(t)`, t ∈ [0,1].** Camera position/target/lens, fold angle, explosion amount, hand presence — all keyframed against normalized scroll/timeline position with smoothstep interpolation, holds at extremes. Because every state derives from t alone, **reversibility is testable**.

3. **Verify numerically in a CLI harness** (`references/verify_harness.py`) before any render:
   - Sweep 101 states; assert rigid-link error < 1e-6, cable length within ±0.05 mm of target, display neutral-plane arclength within ±0.01 mm, object count constant, all vertices finite.
   - **Transform reversibility round-trip**: snapshot all `matrix_world`, drive t through `.12 → .62 → .73 → 1 → .73 → .62 → .12`, compare — max element error **< 1e-7** or the choreography has hidden state.
   - **Outward normals via signed volume**: `bmesh.calc_volume(signed=True)` must be positive per watertight part; negative = inward normals that will shade wrong.
   - **Clearance-envelope sweep**: transform other parts' vertices into the rigid halves' local frames across ~168 poses; count vertices inside a conservative box envelope and track max depth. Label the result conservative (rounded corners need visual review); assert depth < 0.1 mm.
   - Every report carries a `limitations` array ("illustrative kinematics, not manufacturing validation").

4. **Bake scripted motion into an editable timeline** (`references/bake_and_verify.md`): per-frame transform keys on moving objects, camera lens keys, custom-prop keys, plus a **Basis + one shape key per frame** on deforming meshes with the 0→1→0 value envelope at (prev, this, next) frame. Force LINEAR interpolation on all fcurves (CONSTANT for hide_render) — the sampled choreography already contains its easing. In Blender 5 traverse `action.layers → strips → channelbags → fcurves`. Result: a .blend that plays with **no auto-run Python and no MCP connection**.

5. **Verify the bake against the source**: snapshot matrices + sampled evaluated vertices at 16 spread frames via `apply(t)`; reopen the baked file, **clear all frame-change handlers**, `frame_set` each frame, compare — visible object sets equal, world-vertex error < 0.02 mm. Then **render one baked pose independently and SSIM-compare** against the corresponding scripted render: 0.999209 observed; residual difference consistent with independent Cycles sampling.

6. **Export per-frame label anchors** for the website: pick component points, `world_to_camera_view(scene, camera, obj.matrix_world @ local)` per frame, write `[x, 1-y, z>0]` per frame to `anchors.json`. Web labels track 3D parts through the scroll for free.

7. **Ship as a scroll-driven frame sequence** (`references/render_sequence_web.md`): 480 frames at 24 fps (20 s master), dual-resolution WebP sets (desktop 1280×1000 ~24.9 MB, mobile 832×650 ~12.8 MB), a canvas player with an ImageBitmap decode cache capped at **24 bitmaps desktop / 12 mobile** (evict farthest-from-target), adjacent-frame `globalAlpha` cross-blending during continuous motion, DPR capped at 1.5, reduced-motion fallback to chapter stills, and a `?qa=1` perf panel logging rAF intervals, draw ms, long tasks, cache peak. Measured on an Apple-silicon laptop: **rAF p99 ≈ 10.4 ms, zero intervals over 33.4 ms in ~5,800 frames** — and the report states these are browser playback measurements, with canvas resolution and cold-load caveats.

8. **Imagegen-as-targets discipline**: concept images set intent ("resolve a smooth bend radius and sufficient cavity with a functioning rig") — but **never deform geometry to match a still**. "The generated seam is only a visual suggestion. Do not put geometry through itself to match a still."

## LESSONS LEARNED

- Analytic rigs beat constraint stacks for verification: when the fold IS a formula, "does it stretch?" becomes a numeric assertion instead of a hope. The 101-state sweep runs in seconds and catches regressions permanently.
- Baking with per-frame shape keys (480 of them) sounds insane and works beautifully: the deliverable .blend needs no scripts, no handlers, no connection — and the 0.02 mm bake-vs-script check proves nothing was lost in translation.
- **Handlers must be cleared when validating a baked file** — a lingering `frame_change_pre` handler re-applying the script would make the bake verify itself vacuously.
- Signed volume is the cheapest normal-direction test: one bmesh call per part, no ray casting.
- SSIM against an independent re-render is the right "did the bake change the picture?" metric; demanding 1.0 is wrong because Cycles sampling differs run to run — 0.9992 is what "identical scene, different seed" looks like.
- Cross-blending adjacent frames is what makes 24 rendered poses/second feel like 60 fps on scroll — and the honest report says exactly that: "smooth browser presentation does not mean 60 independently rendered poses per second."
- A capped ImageBitmap cache with farthest-eviction is the difference between a scroll site and a browser crash: 480 frames × full-res bitmaps does not fit in memory; 24 does.

## FAILURE CATALOG

| Symptom | Root cause | Fix |
| --- | --- | --- |
| Cable/strap visibly stretches during fold | Spline length free to vary with control handles | Bisection-solve the handle for constant arc length (target ±0.05 mm), then resample at equal arclength |
| Assembly doesn't return to its start pose after scrubbing | Choreography has hidden accumulated state | Make all state a pure function of t; enforce with the reversibility round-trip (<1e-7) |
| Part shades black/wrong from some angles | Inward face normals | `bmesh.calc_volume(signed=True) > 0` assert per part; recalc/fix geometry |
| Baked .blend plays wrong without the script | Reliance on frame-change handlers at playback | Bake transforms + per-frame shape keys; verify with handlers cleared at 16 sampled frames (<0.02 mm) |
| Bake verification passes vacuously | Handler still registered re-applies the script during checks | `bpy.app.handlers.frame_change_pre.clear()` (and `_post`) before comparing baked frames |
| Easing looks stepped after baking | Nonlinear fcurve interpolation resampling the keys | Set every fcurve keyframe to LINEAR (CONSTANT for visibility); easing lives in the sampled choreography |
| Web labels drift off their components | Labels positioned in CSS, not projected from the scene | Export per-frame `world_to_camera_view` anchors; lerp between frames client-side |
| Scroll animation stutters / tab dies | All 480 frames decoded and held as bitmaps | createImageBitmap cache capped 24/12, farthest-from-target eviction, ≤4 inflight fetches, DPR cap 1.5 |
| "60 fps" claim for a frame sequence | Blending conflated with rendered poses | State the truth: 480 rendered poses, adjacent-frame blend during motion, rAF percentiles measured in-browser |
| Geometry interpenetrates to match a concept still | Pushing meshes to match a 2D suggestion | Concept = intent; solve with mechanism math and clearance envelopes; keep the still as a visual target only |

## BEST PRACTICES

- Keep rig math in units that read well (mm) and convert once at the object boundary (×0.001) — avoids both float noise and unreadable literals.
- Store rig parameters as custom props on a single CONTROL object (`fold_degrees`, `explode`) so the baked timeline and the script share one interface.
- Timeline markers named per chapter ("Held open", "Closed", "Exploded"…) double as web scroll chapters.
- Write the verification JSON's `limitations` before the marketing copy; quote only what the harness measured.
- Version the render source commit next to the frames (`render-source-commit.txt`) so any pixel can be traced to the exact code that made it.




# blender-rig-verification — reference: bake_and_verify.md

> Source file: `sources/blender/blender-agent-skills/blender-rig-verification/references/bake_and_verify.md`


# Scripted → baked shape-key pipeline, and how to prove the bake

Goal: a deliverable .blend that plays the full choreography with **no
auto-run Python, no handlers, no MCP connection** — and proof it matches the
scripted source.

## Bake (run after the build/verify passes)

```python
COUNT = 480                       # frames; 24 fps -> 20 s master
apply(0)                          # source choreography at t=0
for obj in dynamic:               # meshes that deform (display, cables, hand)
    if obj.data.shape_keys: obj.shape_key_clear()
for obj in dynamic:
    obj.shape_key_add(name="Basis")

for frame_index, frame in enumerate(range(1, COUNT + 1)):
    scene.frame_set(frame)
    apply((frame - 1) / (COUNT - 1))
    for obj in moving:            # transforms: links, halves, camera, control
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("rotation_euler", frame=frame)
    scene.camera.data.keyframe_insert("lens", frame=frame)
    control.keyframe_insert(data_path='["fold_degrees"]', frame=frame)
    for obj in dynamic:
        key = obj.shape_key_add(name=f"Frame {frame:03}", from_mix=False)
        for v, co in zip(key.data, obj.data.vertices):
            v.co = co.co
        # 0 -> 1 -> 0 envelope: each shape key owns exactly one frame.
        key.value = 0; key.keyframe_insert("value", frame=frames[frame_index-1] if frame_index else 0)
        key.value = 1; key.keyframe_insert("value", frame=frame)
        key.value = 0; key.keyframe_insert("value", frame=frames[frame_index+1] if frame_index < len(frames)-1 else COUNT+1)

# LINEAR everywhere (CONSTANT for hide_render): the sampled choreography
# already contains its easing. Blender 5: actions have layers -> strips ->
# channelbags -> fcurves.
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for p in fc.keyframe_points:
                        p.interpolation = "LINEAR" if fc.data_path != "hide_render" else "CONSTANT"

# Restore Basis vertex positions, add named chapter markers, record method.
scene["animation_method"] = "Baked transforms and relative shape keys; source choreography in blender/sequence.py"
bpy.ops.wm.save_as_mainfile(filepath="scenes/device-animated.blend", compress=True)
```

## Verify the bake against the source (16 sampled frames, < 0.02 mm)

```python
FRAMES = [1, 37, 73, 121, 165, 173, 207, 245, 293, 317, 349, 351, 397, 433, 477, 480]

# 1. Snapshot EXPECTED state from the scripted choreography.
expected = {}
for frame in FRAMES:
    apply((frame - 1) / 479)
    expected[frame] = snapshot()      # matrices + sampled evaluated verts + lens

# 2. Reopen the BAKED file and CLEAR ALL HANDLERS — otherwise a lingering
#    frame_change handler re-applies the script and the bake verifies itself
#    vacuously.
bpy.ops.wm.open_mainfile(filepath="scenes/device-animated.blend")
bpy.app.handlers.frame_change_pre.clear()
bpy.app.handlers.frame_change_post.clear()

# 3. Compare at each frame: identical visible object sets, lens to 1e-4,
#    matrices to 1e-6, world-vertex error below tolerance.
for frame in FRAMES:
    bpy.context.scene.frame_set(frame)
    actual = snapshot()
    assert actual.keys() == expected[frame].keys()
    # per-object vertex comparison, error in mm ...
    assert max_error < 0.02           # observed: matched within 0.000008 mm
```

The snapshot compares matrices for every MESH/EMPTY/CAMERA and ~24 sampled
world-space vertices per mesh (`step = max(1, len(verts)//24)`), so a rig
that "mostly" matches cannot slip through.

## Independent re-render SSIM

Render one baked pose in a fresh process and SSIM it against the
corresponding scripted render. Observed **0.999209** — the residual is
independent Cycles sampling noise, which is exactly what "identical scene,
different seed" looks like. Do not demand 1.0.

```text
# ffmpeg-style SSIM output from the real comparison:
n:1 R:0.999243 G:0.999248 B:0.999136 All:0.999209
```




# blender-rig-verification — reference: render_sequence_web.md

> Source file: `sources/blender/blender-agent-skills/blender-rig-verification/references/render_sequence_web.md`


# Scroll-driven render-sequence website

How the baked Blender timeline becomes a fast scroll site — real numbers from
a 480-frame production sequence.

## Assets

- **480 frames at 24 fps** (20 s master film), rendered once in Cycles
  (1280×1000, 48 samples, denoised; ~1,165 s total on an Apple-silicon
  workstation — record per-frame timings and the render source commit).
- **Dual-resolution WebP sets** chosen by viewport: desktop 1280×1000
  (~24.9 MB total), mobile 832×650 (~12.8 MB). The manifest carries
  `template` and `mobileTemplate` with a `{frame}` placeholder; the player
  picks at init (`innerWidth < 700`).
- **anchors.json**: per-frame `world_to_camera_view` projections of component
  points (`[x, 1-y, visible]` per frame) so HTML labels track 3D parts during
  scroll. Lerp between anchor frames client-side.

## Player core (canvas, not <img> swaps)

```ts
// Decode cache: capped ImageBitmap store, farthest-from-target eviction.
let maxCache = innerWidth < 700 ? 12 : 24;      // bitmaps, not frames
function trim() {
  while (bitmaps.size > maxCache) {
    let farthest = -1, distance = -1;
    for (const i of bitmaps.keys())
      if (Math.abs(i - metrics.targetFrame) > distance) {
        farthest = i; distance = Math.abs(i - metrics.targetFrame);
      }
    bitmaps.get(farthest)?.close();             // close() or leak GPU memory
    bitmaps.delete(farthest);
  }
}
// fetch -> blob -> createImageBitmap(blob), inflight-deduped, max 3 retries,
// prefetch current+next plus one in each scroll direction (max 4 inflight).
```

- **Canvas resolution capped**: `d = Math.min(devicePixelRatio || 1, 1.5)`.
  A 1.8 DPR display at full canvas resolution measurably costs; 1.5 is
  visually indistinguishable here.
- **Adjacent-frame cross-blending**: `continuous = pose * (count-1)`;
  draw frame `i`, then frame `i+1` at `globalAlpha = continuous - i`. This
  is what makes 24 rendered poses/second feel continuous on scroll — and
  the honest report says so: "smooth browser presentation does not mean 60
  independently rendered Blender poses per second."
- **Scroll→pose mapping** with an exponential smoother
  (`displayed += (target - displayed) * (1 - exp(-dt/90))`), a snap when
  close, and a rounding guard so fractional CSS scroll can't strand the
  final pose (`raw > 1 - 1/distance ? 1 : raw`).
- **Reduced motion**: `prefers-reduced-motion` selects unblended chapter
  stills instead of the sequence.
- **?qa=1 perf panel**: logs rAF intervals, canvas `draw_ms`, long tasks
  (PerformanceObserver, guarded — Safari doesn't expose it), cache peak,
  failed frames, bytes. Metrics also land on `window.__metrics` for harness
  capture.

## Measured results (real browser, final assets, Apple-silicon laptop)

| Run | Viewport | rAF p50 | rAF p95 | rAF p99 | Max | >33.4 ms |
| --- | --- | --- | --- | --- | --- | --- |
| Desktop | 1020×861 | 8.3 ms | 10.3 ms | 10.4 ms | 10.5 ms | 0 / 5,801 |
| Mobile layout | 374×666 | 8.3 ms | 10.3 ms | 10.4 ms | 10.5 ms | 0 / 5,802 |
| Desktop, recording | 1020×861 | 8.3 ms | 9.3 ms | 9.4 ms | 142.7 ms | 1 / 5,894 |

Report discipline: these are *browser playback measurements with the final
assets*, display ~120 Hz, canvas DPR capped at 1.5; recording overhead
measured separately from normal playback; cold-load over a public network
not claimed; `draw_ms` is CPU canvas submission, not GPU completion. All 480
frames loaded with zero failures; cache peak stayed at 24/12 bitmaps.

## Delivery checklist

- Initial poster + retry/readable fallback for frame-load failures.
- Validate every WebP header after LFS pull; validate MP4 codec/dimensions/
  frame count/duration.
- Chapter stills for reduced motion; timeline chapter markers in Blender
  double as scroll chapters.
- Record asset byte totals and motion-sampling honesty in the perf doc.




# blender-staged-scene-construction

> Source file: `sources/blender/blender-agent-skills/blender-staged-scene-construction/SKILL.md`


---
name: blender-staged-scene-construction
description: Build large procedural Blender scenes in numbered, checkpointed stages that keep Blender responsive, survive crashes, render in a separate background process, and export verified GLBs. Use when a scene has hundreds of objects or millions of triangles, when bpy.ops operators freeze Blender, when you need deterministic rebuilds (build_all.py), background Cycles renders, honest viewport performance numbers, GLB export hygiene, or validation.json/known_limits reporting. Triggers: "procedural Blender scene", "staged build", "Blender froze", "from_pydata", "background render", "export GLB", "rebuild script".
---

# Blender staged scene construction

The core discipline: **many small numbered stages, each saving the .blend, each inspected before the next — and never a mesh operator in a hot loop.**

## The method

1. **Numbered stage scripts.** One file per stage: `01_foundation.py`, `02a_hall.py`, `02b_towers.py`, … `19_scene_record.py`. Run them in order through your Blender MCP wrapper (see the `blender-mcp-isolated-sessions` skill). **Inspect the viewport between stages.** These are sequential construction scripts, not an idempotent editor — replaying a stage into a finished scene duplicates geometry; say so in the README.

2. **Direct mesh construction, not operators.** Build repeated detail with `mesh.from_pydata(verts, [], faces)` + `bpy.data.objects.new` + collection link. Reserve `bpy.ops` for one-off actions. This single change is what took a real build from "Blender froze, owner force-quit" to a responsive 7-million-triangle scene. See `references/mesh_checkpoint_pattern.py` for the `box()`/`cone()` helpers and the `checkpoint()` merge.

3. **Checkpoint after every stage.** Snapshot `_before = set(scene.objects)` at stage start; at the end, merge **only this stage's new meshes**, grouped by material, by concatenating `matrix_world`-transformed verts/faces into one mesh per material — no `bpy.ops.object.join` loops. Then `bpy.ops.wm.save_as_mainfile`. If a later stage crashes or freezes, you reopen the last checkpoint, not the whole project.

4. **Instance what repeats.** 210 render mesh instances sharing 63 unique meshes kept unique geometry at 406,383 polygons while the visible scene totalled ~7.02M rendered triangles. Keep hidden source meshes for repeated forests/architecture and instance them.

5. **Deterministic full rebuild path.** A `build_all.py` that execs every stage into one namespace (`{'__name__': '<build>', 'PROJECT_ROOT': ...}`) reproduces the scene headlessly:
   ```sh
   blender --factory-startup --python outputs/source/build_all.py
   ```
   Document that it replaces the active scene — run it in a new file.

6. **Render in a separate background process, never in the live session.** `references/render_preview.py` sets Cycles explicitly (engine, samples, denoising, adaptive threshold, bounces, `threads_mode='FIXED'` with a thread count that leaves cores for the GUI), then:
   ```sh
   blender -b scene.blend --python render_preview.py
   ```
   The interactive Blender stays open and usable while the final render runs (observed: ~84 s for a 1440×1800, 128-sample Cycles frame on an Apple-silicon box).

7. **Measure viewport performance honestly.** `references/viewport_cadence.py` records intervals between `SpaceView3D.draw_handler_add(..., 'WINDOW', 'POST_PIXEL')` callbacks during a bounded scripted orbit (2 s warmup, 20 s measurement, restores the view after), and writes a JSON whose `metric` field states in words: *"draw callback cadence … not GPU-present frame time or a gameplay FPS guarantee."* A real result looked like: median 11.55 ms, p95 16.95 ms, p99 21.56 ms at a 2137×1222 region. Never present screenshot time, render time, or cadence as an FPS benchmark.

8. **GLB export hygiene** (see `references/glb_export_and_verify.md`):
   - Keep CURVE/FONT objects editable in the .blend; for export only, create **evaluated mesh copies** (`bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)`), select them plus all meshes, export with `use_selection=True, export_apply=True, export_cameras=False, export_lights=False`, then delete the copies.
   - Stamp provenance into scene custom properties: `S['Reference']`, `S['Concept']`, `S['Authoring']`, `S['Limitations']`.
   - `bpy.ops.file.pack_all()` before saving so textures travel with the .blend.
   - **Verify the GLB in a SEPARATE background Blender process** that re-imports it and records mesh count, triangle count, materials-present, bytes into `export-verification.json` (real: 446 meshes / 657,568 tris / 33 materials / all materials present / 14.4 MB).

9. **Low-res critique loop before the final.** Render ≥3 lower-resolution review frames, inspect each, write down what was wrong (lettering, silhouette overlap, framing, lighting), fix, and only then render the high-res final. Record the reviews in the README.

10. **Ship `validation.json` with `known_limits`.** Geometry counts, render config, what was verified (each item an action you actually performed), and a `known_limits` list that states plainly what the scene is NOT (interpretation not replica, LDR authored textures not scanned PBR, cadence not FPS, no interior, etc.). Template in `references/validation.json`.

11. **Imagegen textures: prompt for a material, not a picture.** The working formula (full prompts in `references/imagegen_texture_prompts.md`): *"seamless tileable PBR base-color texture … flat orthographic close-up surface scan … even neutral diffuse lighting, no directional cast shadows, no perspective, no sky, no objects, no text, no borders … this is a material texture for box projection, not a finished landscape illustration."* Then apply with blended box projection and record in the README that these are authored LDR appearance assets, not calibrated scans.

## LESSONS LEARNED

- **bpy.ops mesh operators at scale freeze Blender.** A detail pass built from operator calls made the GUI unresponsive; the owner closed Blender and work was lost. The recovered build did all repeated detail via `from_pydata` and per-material merging — same machine, 295 objects, 7.02M rendered triangles, responsive 11.55 ms median viewport cadence.
- Per-stage `.blend` checkpoints convert any crash into a one-stage redo. A 19-stage build with no checkpoints is 19 stages of risk.
- Merging "everything so far" each stage re-processes old geometry; merging only `set(scene.objects) - _before` grouped by material keeps stage cost proportional to what the stage added.
- A background `blender -b` render with `threads_mode='FIXED'` (e.g. 6 of many cores) finishes the final frame without freezing the interactive review session. Rendering in the live session blocked exactly when the owner wanted to keep inspecting.
- Three review renders caught lettering, beard/smile overlap, sleeve contour, lighting, and framing errors that the geometry queries never could. Geometry validity ≠ visual correctness.
- Honest metrics build trust: labeling the cadence JSON "not a 60-fps guarantee" and listing `known_limits` is what let the results be quoted without caveats later.

## FAILURE CATALOG

| Symptom | Root cause | Fix |
| --- | --- | --- |
| Blender UI freezes during a detail pass; must be force-quit | Hundreds/thousands of `bpy.ops.mesh.*` operator calls, each doing context switches and depsgraph churn | Build repeated geometry with `mesh.from_pydata`; merge per material at stage end with the checkpoint pattern |
| Re-running a stage duplicates everything | Stage scripts are sequential constructors, not idempotent editors | Restore from the previous checkpoint .blend before re-running; document non-idempotency in the README |
| Final render blocks the interactive session for minutes | Rendering in the live GUI process | Render via `blender -b scene.blend --python render_preview.py` with fixed thread count; keep the GUI for review |
| GLB has no text / missing curve geometry | CURVE/FONT objects don't export as intended directly | Create evaluated mesh copies for export, `export_apply=True`, delete copies after; keep editable sources in the .blend |
| GLB looks wrong in viewers vs Cycles render | glTF can't carry Cycles area lights or all procedural shader detail | `export_cameras=False, export_lights=False`; state the limitation in `S['Limitations']` and validation.json; verify by re-import in a separate background process |
| "60 fps" claim collapses under scrutiny | FPS inferred from a still, render time, or unlabeled draw callbacks | Measure POST_PIXEL draw-callback intervals in a bounded orbit and label the JSON as cadence, not GPU-present timing |
| Textures look like photos of landscapes when applied | Imagegen prompt asked for a scene, not a surface | Use the material-texture prompt formula: flat orthographic scan, even lighting, no shadows/perspective/borders, "not an illustration" |
| Merged meshes lose smooth/flat shading | Polygon `use_smooth` flags dropped during manual merge | Carry `p.use_smooth` through the merge (see reference code) |

## BEST PRACTICES

- Save the .blend at the end of every stage AND keep at least one versioned earlier .blend (`*-v1.blend`) as a recovery point.
- Put shared helpers (`box`, `cone`, `beam`, `arch`, `checkpoint`, `mesh`) in a `common.py` imported by all stages; stages stay short and declarative.
- Multiple named cameras (portrait, hero, low-angle, aerial) cost nothing and make review renders comparable across stages.
- Save the .blend in a maximized material-preview viewport with the deliverable camera active — the next person (or agent) opens the file already looking at the product.
- Write the README's performance and limits sections BEFORE declaring done; if you can't state what it is not, you haven't verified what it is.




# blender-staged-scene-construction — reference: glb_export_and_verify.md

> Source file: `sources/blender/blender-agent-skills/blender-staged-scene-construction/references/glb_export_and_verify.md`


# GLB export hygiene + independent re-import verification

## Export (run in the authoring scene, after the final checkpoint)

```python
import bpy, json

S = bpy.context.scene
OUT = "/path/to/outputs"

# 1. Provenance travels inside the .blend itself.
S["Reference"] = "reference/photo.png"
S["Concept"] = "reference/concept.png"
S["Authoring"] = "Authored with Blender MCP. All meshes procedural, no downloaded models."
S["Limitations"] = ("Stylized approximation; no rig. "
                    "GLB lighting differs from Cycles.")

bpy.ops.file.pack_all()                       # textures travel with the .blend
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/Scene.blend")

# 2. Convert CURVE/FONT to evaluated mesh COPIES for export only;
#    the editable sources stay in the .blend.
bpy.ops.object.select_all(action="DESELECT")
deps = bpy.context.evaluated_depsgraph_get()
converted = []
for o in list(S.objects):
    if o.hide_render:
        continue
    if o.type == "MESH":
        o.select_set(True)
    elif o.type in ("CURVE", "FONT"):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)
        cp = bpy.data.objects.new(o.name + " [export mesh]", me)
        S.collection.objects.link(cp)
        cp.matrix_world = o.matrix_world.copy()
        cp.select_set(True)
        converted.append(cp)

# 3. Geometry+materials only. No cameras, no lights (glTF can't carry the
#    Cycles lighting anyway — say so in Limitations).
bpy.ops.export_scene.gltf(
    filepath=OUT + "/Scene.glb", export_format="GLB",
    use_selection=True, export_apply=True,
    export_cameras=False, export_lights=False)

# 4. Delete the export copies; the .blend keeps editable curves/fonts.
for o in converted:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/Scene.blend")
```

## Verify in a SEPARATE background Blender process

Never trust the export call's exit status. Re-import the GLB where the
authoring scene is not loaded:

```sh
blender --factory-startup -b --python verify_glb.py -- /path/to/Scene.glb
```

```python
# verify_glb.py
import bpy, json, sys

path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.import_scene.gltf(filepath=path)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
tri = 0
for o in meshes:
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh(); me.calc_loop_triangles()
    tri += len(me.loop_triangles); ev.to_mesh_clear()
report = {
    "glb_reimport_success": True,
    "mesh_objects": len(meshes),
    "triangles": tri,
    "materials": len(bpy.data.materials),
    "all_meshes_have_materials": all(len(o.data.materials) > 0 for o in meshes),
}
open("export-verification.json", "w").write(json.dumps(report, indent=2))
print(json.dumps(report))
```

A real passing report: 446 mesh objects, 657,568 triangles, 33 materials,
all meshes with materials, 14.4 MB GLB.




# blender-staged-scene-construction — reference: imagegen_texture_prompts.md

> Source file: `sources/blender/blender-agent-skills/blender-staged-scene-construction/references/imagegen_texture_prompts.md`


# Imagegen prompt formula for material/environment textures

The recurring failure: ask an image model for "a cliff" and you get a painting
of a cliff — perspective, shadows, sky, composition. Useless on geometry.
The working prompts all share one skeleton:

1. **Declare the artifact type up front:** "seamless tileable photorealistic PBR base-color texture", "square texture atlas containing one continuous surface only", "panoramic 2:1 equirectangular sky dome".
2. **Force the camera:** "flat orthographic close-up surface scan", "no perspective".
3. **Kill lighting direction:** "even neutral diffuse lighting with no directional cast shadows, no specular highlights".
4. **Ban contaminants explicitly:** "no sky, no landscape, no objects, no text, no borders", "no plants growing out, no windows, no doors".
5. **Specify scale and structure** so it tiles at the right density: "irregular fractured slabs 30 cm to 1 m across; diagonal and vertical cracks, NOT regular masonry", "stone blocks about 40-70 cm wide and 20-35 cm high".
6. **Name the intended use, negatively:** "This is a seamless material texture for box projection onto a modeled cliff, **not a finished landscape illustration**."
7. **Record provenance and limits afterward:** in the README state these are *authored LDR appearance assets, not calibrated scans or a measured HDR environment*; bump is derived from color; applied with blended box projection.

## Worked example — rock base color

> A seamless tileable photorealistic PBR base-color texture of weathered grey-brown schist cliff bedrock, square texture atlas containing one continuous surface only. Flat orthographic close-up surface scan. Deep angular fractured geological plates, pale mineral quartz veins, fine craggy chips and cracks, subtle dark green lichen in sheltered seams, desaturated cool grey brown stone. Irregular fractured slabs 30cm to 1m across; diagonal and vertical cracks, NOT regular masonry and NOT horizontal wavy stripes. Even neutral diffuse lighting with no directional cast shadows, no perspective, no sky, no landscape, no objects, no text, no borders. Extremely sharp detailed realistic mineral grain. This is a seamless material texture for box projection onto a modeled castle cliff, not a finished landscape illustration.

## Worked example — weathered masonry

> A single seamless photographic base-color material texture of heavily weathered medieval limestone ashlar masonry, square orthographic surface scan. Small uneven rectangular stone courses, each individual stone irregularly chipped and worn, narrow eroded lime mortar, varied subtle warm grey, beige-grey and charcoal-grey mineral colors. Centuries-old vertical damp stains, scattered pale crusty lichen, damp dark crevices. Sophisticated organic non-repeating weathering; NO pristine regular modern brick grid. Stone blocks about 40-70 cm wide and 20-35 cm high. Fine rough pitted grain, extremely high photographic detail. Even neutral overcast diffuse illumination, no perspective, no directional cast shadows, no specular highlights. Edge-to-edge continuous stone wall texture only, no plants growing out, no windows, no doors, no text, no borders. Intended for physically based Blender material, not an illustration.

## Worked example — sky dome

> A photorealistic overcast storm sky environment texture, panoramic 2:1 equirectangular sky dome. Sky only, absolutely no ground, horizon objects, buildings, mountains or trees. Dense broad layered grey stratocumulus and dramatic soft rolling storm clouds, physically realistic large cloud masses and fine vapor edges, subtle pale bright opening high on the left as daylight source. Low near-horizon clouds lighter and hazier; overhead clouds darker blue-grey. Natural daylight, desaturated slate grey, atmospheric and cinematic but photographic, not fantasy, not painterly. Seamless left/right panorama, no visible sun disk, no text or borders. Avoid uniformly mottled noise; clouds must have large coherent sweeping layered shapes.

Note in the README: an LDR authored environment texture is not a calibrated
HDR light probe — separate scene lights and volume provide the actual lighting.




# concept-target-visual-gate

> Source file: `sources/blender/blender-agent-skills/concept-target-visual-gate/SKILL.md`


---
name: concept-target-visual-gate
description: Gate visual work against a concept target with structured concept prompts, independent fresh-context reviewers, honest scoring ledgers, and screenshot-verified milestones — never lowering the target to declare success. Use when building any scene/game/render toward a visual target, when writing an autonomous-build master prompt, when a build "works" but doesn't look right, when reviewing captures vs concept, or when the user says "concept first", "compare against the target", "visual gate", "screenshot or it didn't happen", "autonomous build brief".
---

# Concept-target visual gate

The rule that makes everything else honest: **the concept target is fixed; the build moves toward it; mismatches are recorded, never explained away.**

## The method

1. **Concept first, before any geometry.** Generate (or obtain) a target image and keep both the image and the exact prompt. The concept is a *persistent visual target*, not a deliverable. Label it everywhere as "generated concept, not a render of the model" — a pretty concept is not evidence the scene meets it.

2. **Write the concept prompt with a fixed structure** so it is reviewable and re-usable. Template in `references/concept_prompt_template.md` — fields: use case, asset type, primary request, input images (which image is the sole authority for composition/identity/lighting), scene/backdrop, subject, style/medium, composition/framing (exact aspect ratio and camera height), lighting/mood, color palette, verbatim text, constraints, and an explicit **Avoid:** list (distorted hands, extra fingers, fused bodies, watermark, fantasy drift…).

3. **Build a small playable/renderable version early**, capture actual in-engine screenshots, and inspect them against the concept **at comparable camera angles**. Compare in this order: silhouette → proportion → composition → color → material detail → lighting → atmosphere → small scene details. List concrete differences, fix, capture again. Do not stop at a successful compile or a first render.

4. **Use an independent fresh-context reviewer.** A separate reviewer (agent or human) that has NOT built the scene scores captures against the target on a **gated ladder: composition → light → material → detail**. A low gate blocks higher gates. The reviewer never sees your self-assessment first. Ledger example: `references/visual_review_ledger.md` — a real project plateaued at **3.0/10** across six structural revisions, and the ledger says so, in public, in the release notes.

5. **Never lower the target.** When the score stalls, record the plateau and the remaining issues (e.g. "large planar massing, texture-driven rather than physical wear, insufficient distance separation"), keep the concept unchanged, and ship the release with the limitation stated. "The concept is preserved unchanged; the release is a functional deliverable with this art limitation recorded."

6. **Screenshot-or-it-didn't-happen milestones.** Every milestone ends with real captures (with HUD if a game) written to disk, then *opened and judged*. A screenshot you have not looked at does not count as verification. Self-check flags (`-autoStart N -screenshotAt a,b,c -quitAfter N -fpslog`) make this scriptable.

7. **STATE block in the README that is always true**: what is in the build, what is verified, what is open. Update it at every commit. Push at least hourly during autonomous runs.

8. **If the work is an autonomous build, write the master prompt like `references/autonomous_build_brief.md`**: role + full autonomy, everything from the command line (batch mode only — never assume a human clicks), visual verification non-negotiable, git discipline, performance floor with vsync explicitly off, "no placeholder shame", explicit known-traps list, and a definition-of-done checklist the agent must check before stopping.

9. **Package desktop builds outside cloud-synced folders** and read `references/macos_packaging_pitfalls.md` before shipping a signed macOS app: File Provider metadata silently breaks signatures, and AppKit's window-restoration flush can hitch the main thread — with the A/B/A evidence pattern for proving it.

## LESSONS LEARNED

- **The target can survive the project.** One game shipped fully playable and tested while its visual gate sat at 3.0/10. The honest ledger preserved credibility; pretending closeness would have destroyed it.
- A reviewer that built the scene will rationalize it. Fresh context caught "duplicate older capture submitted as new evidence" and *declined to count unshown changes as failure* — the independence cuts both ways, which is exactly why it is trusted.
- Gated ladders prevent "great lighting!" from masking a broken composition. Score gates in order; a blocked gate caps the verdict.
- Imagegen concepts and engine captures drift apart silently unless you capture at *comparable angles*. "Same idea, different framing" hides 80% of the mismatch.
- In one photo-recreation project the delivered mesh scene was *less* realistic than the generated concept, and the README said exactly that: "The generated concept is more realistic than the delivered mesh scene, and that mismatch remains unresolved." That sentence cost nothing and bought permanent trust.
- Vsync silently caps FPS; runtime-generated textures and shader keyword toggles get stripped from builds; animation clips with root travel baked in make characters skate. These go in the brief's known-traps list so they are paid for once, ever.
- **Never deform geometry to match a still.** A concept seam is "only a visual suggestion" — resolve it with a functioning rig and real clearance, not by pushing meshes through each other until the pixels match.

## FAILURE CATALOG

| Symptom | Root cause | Fix |
| --- | --- | --- |
| Review rounds keep "passing" but the scene still looks wrong | Builder reviewing own work; ungated holistic score | Independent fresh-context reviewer; gated composition→light→material→detail ladder; written ledger |
| "Looks close to concept" claim collapses on side-by-side | Captures at incomparable angles; target quietly weakened | Re-capture at the concept's framing; restore the original target; record mismatch as open |
| Milestone reported done, nothing to look at | Verification claimed without inspected captures | Rule: an unviewed screenshot is not verification; capture with HUD, open it, judge it, then commit |
| Signed macOS app fails codesign or won't launch after copying | Cloud-storage File Provider attaches xattrs (`com.apple.FinderInfo`, File Provider flags) to the bundle | Build in a worktree outside cloud-synced Documents; clear xattrs; re-sign; verify with codesign |
| Recurring long frame at a fixed time in a windowed macOS player | AppKit `NSPersistentUIManager.flushAllChanges` encoding restorable state on the main thread | Set app-local `NSDisablePersistence=true` in the bundle's Info.plist, verify exact bundle ID first, re-sign; A/B/A test; re-check on OS upgrades (undocumented key) |
| FPS "regression" that isn't | Vsync silently capping; recording overhead conflated with playback | Turn vsync off explicitly; measure normal playback separately from recording runs |
| Concept mismatch "fixed" by breaking the model | Deforming geometry to match a still image's suggestion | Treat the still as intent; solve with real mechanism/clearance; keep geometry physically consistent |

## BEST PRACTICES

- Keep concept prompts and chosen images in the repo (`concepts/`, `prompts/`) next to the captures that try to match them.
- Number review rounds in the ledger and give each a one-line cause: what changed, what score, what still blocks.
- Separate evidence types in your claims: source tests, runtime probes, visual review, performance measurement, publication, and user acceptance are different gates — never let one stand in for another.
- When you ship below the gate, ship the ledger with it. "Not passed" is a status, not a failure of process.




# concept-target-visual-gate — reference: autonomous_build_brief.md

> Source file: `sources/blender/blender-agent-skills/concept-target-visual-gate/references/autonomous_build_brief.md`


# Autonomous-build master prompt — the pattern

Distilled from a brief that produced a complete, tested, published game from
an empty folder. Section order matters: identity → non-negotiables → product
spec → feel → process → definition of done. Adapt the product sections;
keep sections 0 and 5 nearly verbatim.

## 0. Non-negotiables (copy these)

1. **Autonomous.** No clarifying questions. If something is ambiguous, pick
   the option that looks best on camera and note it in the README.
2. **Everything runs from the command line.** The engine is driven in batch
   mode (`-batchmode -nographics -executeMethod ...` for setup/builds,
   `-runTests` for tests, a windowed player with flags for self-checks).
   Never assume a human will click in an editor.
3. **Verify visually.** Every milestone ends with the built player
   auto-playing N seconds via a self-check flag and writing real screenshots
   (with HUD) to disk; then you OPEN those screenshots and judge them.
   A screenshot you have not looked at does not count as verification.
4. **Git discipline.** Commit after every working milestone. Push at least
   every hour. The README has a `STATE` block at the top that is always true:
   what is in the build, what is verified, what is open.
5. **Performance floor.** 60 FPS minimum at 1920×1080 on the target machine
   with all effects on. Turn vsync off explicitly (it silently caps you).
   FPS counter in the HUD; log FPS to file in self-check runs.
6. **No placeholder shame.** Grey boxes are fine at hour 1 and unacceptable
   at the end. Every visible thing gets a real material, real lighting, and
   a shadow.

## Process skeleton that worked

1. **Hour 0:** engine project from the CLI, `tools/` with `setup.sh`,
   `test.sh`, `build.sh`, `play.sh`, and a grey-box world with a screenshot
   flag BEFORE anything pretty.
2. **Self-check harness in the player:** flags like
   `-autoStart N -autoFly N -autoKill N -autoRestart N -screenshotAt a,b,c
   -quitAfter N -fpslog`. `-autoKill` must trigger the REAL end path so you
   can screenshot the finale. Add per-feature perf toggles
   (`-noShadows -noPost -noSsao ...`) so you can bisect frame cost.
3. **Milestones, each committed and screenshot-verified:** blockout+movement →
   combat → beauty pass → feel pass → title/intro/ending/restart → audio →
   balance/bugs → **critic pass: open five screenshots from different
   moments, write down what looks bad, fix it.**
4. **Tests:** ≥20 EditMode/PlayMode tests over the core math and state
   machines. Keep it green.
5. **Known traps (paid for already — put them in your brief):**
   - vsync silently capping FPS;
   - runtime-generated textures and shader keyword toggles stripped from
     builds — ship real texture assets and material variants;
   - runtime static batching creating giant grey planes;
   - animation clips with root travel baked into the hips — strip it or the
     character skates/jitters; verify by logging hips local position per
     frame (lateral range < 0.5 m);
   - FBX importer not exposing new animation takes until the importer's clip
     list includes them;
   - `VideoPlayer.frame` being -1 before the first frame;
   - a stale editor process holding the project lock after an interrupted
     batch run.
6. **Final deliverable:** signed/quarantine-stripped build, README with
   accurate STATE block, `shots/` with 8+ verified screenshots covering the
   whole loop, clean git history.

## Definition of done (check every box before stopping)

- [ ] Full loop in ONE built-player run driven by flags, with inspectable
      screenshots: title → start → gameplay → finale → restart that actually
      works in the built player.
- [ ] 60+ FPS at 1080p with everything on, FPS shown in HUD.
- [ ] Controls never fight the player (no camera fighting the mouse, etc.).
- [ ] The world reads as a lived-in place, not a grid of boxes.
- [ ] Audio states + one-shots + procedural beds.
- [ ] Tests green, README STATE accurate, pushed.

Close the brief with: "Do not stop at 'works'."




# concept-target-visual-gate — reference: concept_prompt_template.md

> Source file: `sources/blender/blender-agent-skills/concept-target-visual-gate/references/concept_prompt_template.md`


# Concept target prompt — structural template

Battle-tested shape for a persistent visual target. The field names are the
point: they force composition authority, palette, and an explicit Avoid list
before any generation happens. (Example values are from a real two-person
event-photo recreation; substitute your subject.)

```text
Use case: stylized-concept

Asset type: persistent visual target for a Blender scene recreation

Primary request: Transform the reference photo into a polished cinematic
Blender 3D render concept while preserving the same composition, poses,
relative heights, clothing silhouettes, facial expressions, and room setting.

Input images: Image 1 is the sole composition, pose, wardrobe, identity, and
lighting reference.

Scene/backdrop: <architectural shell, fixed props, light sources, background
extras — name every element the camera will check later>.

Subject: <who/what, full wardrobe and pose description, relative heights in
percent, what each hand is doing>.

Style/medium: high-end stylized Blender 3D render, realistic proportions,
simplified but expressive likenesses, clean low-to-mid-poly forms, beveled
hard surfaces, physically plausible materials, not a flat illustration.

Composition/framing: vertical 3:4 portrait, eye-level slightly wide camera,
figures fill the frame head to shoes, left figure ~10 percent taller, bodies
nearly touching, <prop> clipped by left edge, <ceiling fixtures> visible.

Lighting/mood: vivid event lighting with saturated cobalt key and underlight,
hot magenta rim and ceiling glow, warm-white room fill, glossy floor
reflections, happy candid mood.

Color palette: electric blue, violet, magenta, charcoal black, white, subtle
warm skin tones under colored light.

Text (verbatim): "03"

Constraints: preserve the two-person layout and the suit-versus-jersey
wardrobe contrast; keep faces unobstructed and both smiles visible; keep all
anatomy plausible; no extra foreground people; no watermark.

Avoid: photoreal camera noise, distorted hands, extra fingers, fused bodies,
misplaced glass, illegible number, fantasy setting, generic studio backdrop.
```

Notes:

- "Input images: Image 1 is the sole … reference" establishes an authority
  split when multiple images are in play — later drift almost always traces
  back to an unstated authority.
- The **Avoid:** list is where you spend your scar tissue: every item in it
  was observed in a real failed generation.
- Save the exact final prompt next to the chosen image. "The prompt that
  worked" is an asset; regenerate-from-memory is not reproducible.




# concept-target-visual-gate — reference: macos_packaging_pitfalls.md

> Source file: `sources/blender/blender-agent-skills/concept-target-visual-gate/references/macos_packaging_pitfalls.md`


# macOS packaging pitfalls (signed game/app bundles)

Two traps cost real days on a shipped Unity build. Both generalize to any
signed macOS bundle produced by an automated pipeline.

## Trap 1 — File Provider metadata corrupts signed bundles

Symptom: `codesign` fails on a freshly built .app, or signatures break
*after* the build succeeds; startup then times out.

Root cause: the build output lived inside a cloud-synced Documents folder.
macOS File Provider attached `com.apple.FinderInfo` and File Provider
xattrs to the bundle, mutating it after signing. Clearing xattrs and
re-signing worked — then the metadata REAPPEARED.

Fix: **keep build outputs in a dedicated worktree outside any cloud-synced
location** (i.e. not under iCloud Documents/Desktop). Clear xattrs, verify
the bundle ID, sign, verify with codesign — all inside the worktree. Treat
"the folder syncs to the cloud" as a build-breaking property of a path.

## Trap 2 — AppKit window-restoration flush hitches the main thread

Symptom: a recurring long frame at a nearly fixed time on the self-check
clock (~12.5 s into runs). Engine-side stages all measured short; an uncapped
run still showed a ~58 ms between-iteration gap. A graphics-state trace
returned an EMPTY 278-byte collection — *unavailable evidence, not proof of
zero shader compilation* (do not treat a broken probe as a negative result).

Root cause: a native sample caught AppKit's `NSPersistentUIFlushScheduler`
calling `NSPersistentUIManager.flushAllChanges`, synchronously encoding
restorable window state and querying WindowServer on the main thread.

Fix (A/B/A-verified): copy the app, set `NSDisablePersistence=true` in its
own `Contents/Info.plist`, re-sign the copy, rerun. The diagnostic's maximum
frame time dropped to 11.65 ms; reverting brought the hitch back
(~25 ms total, ~23 ms between loops). That copy-modify-recheck A/B/A shape
is what makes the claim credible.

Discipline around the fix:

- **Verify the exact bundle identifier before touching the plist**; refuse to
  configure any other app. Never write machine-wide or user preferences;
  per-bundle only.
- `NSDisablePersistence` is an **undocumented** key. Record that plainly, keep
  the A/B evidence in the repo, and recheck on OS upgrades and before adding
  multiple native windows. (Historical note: Mozilla implemented then removed
  it after multi-window/fullscreen side effects.)
- Implement your own in-app reset (e.g. R to restart) so disabled restoration
  loses nothing.
- Exclude diagnostic runs from sustained acceptance metrics; run the
  acceptance pass as a separate clean package (all effects on, real
  keyboard/mouse play) before claiming the budget is met.




# concept-target-visual-gate — reference: visual_review_ledger.md

> Source file: `sources/blender/blender-agent-skills/concept-target-visual-gate/references/visual_review_ledger.md`


# Visual acceptance ledger — worked example (anonymized)

Target: `concepts/harbor-target.png`. It is an imagegen target, not an engine
capture. Reviewer is a separate fresh-context agent using a gated
composition/light/material/detail ladder. No subjective gameplay acceptance
is inferred.

1. First rendered scene: **2.5/10**, composition gate blocked. Missing harbor
   depth, flat glowing facade, repeated black paving marks.
2. Revised capture: **2.8/10**, gate blocked. Props improved but cropped
   crane/flat background persisted.
3. Evidence correction: duplicate older capture detected. Reviewer explicitly
   declined to count unshown changes as a failed implementation. No new score.
4. Structural change: generated cloud sky, bounded water with sky environment
   and wave normals; framed/grounded crane; ship masts; rear quays; authored
   corrugated awning; real paving slabs. Round 5: **3.0/10**; continuous quay
   bands and primitive asset massing still block target match.
5. Removed continuous rear strips, localized docks, reduced distant detail
   contrast, rebuilt awning as a sloped corrugated mesh, moved composition
   closer to target. Round 6: **3.0/10**. Direction improved; scene still
   sparse, materials and models substantially less detailed than target.
6. Final structural pass adds an original multi-deck carrier behind the shop
   and a stronger right-hand ship silhouette, adjusts lighting, and retains
   known mismatches rather than lowering target.

The visual target has not passed. Do not describe this release as close to
the concept. The target is retained for further work. The complete playable
mission and publication are independent deliverables.

## Final independent result

The final bounded review remained **3.0/10**, with the first gated visual
tier still unmet. The reviewer confirmed a plateau across the structural
revisions. Remaining issues: large planar cargo massing, duplicated vessel
construction, texture-driven rather than convincingly physical wear,
insufficient distance separation and material detail, and simpler foreground
construction. No gameplay, control, animation or performance verdict was
inferred from the stills. The concept is preserved unchanged; the release is
a functional playable deliverable with this art limitation recorded.

---

Why this ledger works: numbered rounds, one cause per round, scores that are
allowed to stay flat, an independence incident (round 3) that proves the
reviewer is not a rubber stamp, and a closing paragraph that forbids
success language. Copy the shape, not the scores.




# voxel-diorama-blender

> Source file: `sources/blender/blender-agent-skills/voxel-diorama-blender/SKILL.md`


---
name: voxel-diorama-blender
description: Author voxel dioramas in Blender with batched per-(group,palette,shade) meshes, deterministic epsilon insets that kill coincident-face artifacts, and sRGB-correct palette shading — plus export the same procedural scene to an interactive web viewer by replaying the generator with monkey-patched capture. Use when building voxel art, isometric dioramas, cube-based scenes, when coincident coplanar faces cause black patches, when object count explodes past thousands, when converting Blender Z-up to web Y-up, or when the user says "voxel", "diorama", "isometric cubes", "blender to web", "export scene as JSON", "instanced blocks".
---

# Voxel diorama in Blender (+ Blender-to-web export)

One self-contained deterministic script in, renderable diorama and web-ready JSON out. Proven at **~28k voxel cells → ~57 Blender objects → 17,156 exported static blocks + 21 animated actors**.

## The method

1. **One deterministic bpy script** with clear component functions and a fixed `random.seed()` (reseed per pass: base build 82, detail pass 904, polish pass 905). Must run with `blender -b -P build.py -- OUTPUT_DIR`. No external assets, no addons.

2. **Batch every cube into per-(group, palette, shade) buckets.** `box()` only appends verts/faces to a `defaultdict` bucket keyed by `(GROUP, color, shade)`; a final `compile_scene()` builds one mesh per bucket with `from_pydata` and links it into a per-group collection. This is how 28k cells become ~57 objects — under any engine's per-object overhead and far under an 8,000-object budget. Full code: `references/voxel_core.py`.

3. **Kill coincident-face black patches with deterministic epsilon insets.** Adjacent unit cubes share exact coplanar faces → z-fighting/black patches. Inset every block by
   ```python
   eps = min(min(w, d, h) * 0.025, 0.0015 + (total_blocks_so_far % 17) * 0.00009)
   x += eps; y += eps; z += eps; w -= 2*eps; d -= 2*eps; h -= 2*eps
   ```
   The `min(dim)*.025` scales the gap with block size; the `%17` jitter makes gaps deterministic but non-uniform so no two neighbors re-share a plane. Invisible at diorama scale, fatal-looking when absent.

4. **Palette: hex table × 4 shade factors, converted sRGB→linear properly.** ~37 named hexes, each expanded with factors `[0.86, 0.95, 1.0, 1.07]`, each channel run through the real transfer curve:
   ```python
   def lin(c): return c/12.92 if c < .04045 else ((c+.055)/1.055)**2.4
   ```
   Pick shades via weighted `random.choices(range(4), [1,3,7,1])` so the mid shade dominates and variation reads as handcrafted, not noisy. Skipping the sRGB→linear step makes everything washed out or muddy — this was a real fix.

5. **Structure reads at thumbnail scale.** Terrain layers, a dominant stepped tower, a separate water feature, market/houses/trees/figures as named GROUPS — group names become Blender collections and later web scene-graph buckets. Keep one skyline-dominant silhouette; entrances and secondary towers smaller than the main tower.

6. **Presentation**: orthographic cameras (hero + 3 detail close-ups + a keyframed 20-second turntable with a TRACK_TO constraint), warm area "sun" with haze, AgX view transform with slight exposure lift, big neutral backdrop plane. Support a preview env var (`SCENE_PREVIEW=1`) that drops to one camera at half resolution and ~16 samples for a fast critique loop. Write `scene_stats.json` (per-group block counts, object count).

7. **Render low-res first, inspect, fix, re-render** — the same critique loop as any gated visual work. Verify: script exits 0, .blend reopens, PNG exists, and visual inspection confirms no cropping, missing materials, floating pieces, obstructed focal features, or illegible lighting. "Do not stop after merely writing code or creating files."

## Blender-to-web: export by replay

8. **Don't parse the .blend — replay the generator.** The exporter (`references/export_to_web_json.py`) reads the generator's source, truncates everything from its final build-call line onward, `exec()`s the prefix, then **monkey-patches `box()` and `person()`** to capture records instead of meshing:
   - patched `box()` appends `[x,y,z,w,d,h,color,shade,GROUP]` (rounded to 4 decimals) to a static list — skipping fluid/overlay groups that the web viewer re-implements;
   - patched `person()` lets the real function run into a per-call capture buffer, recenters the parts to the figure origin, and stores `{x,y,z, parts, pose}` as an animated actor.
   Because the capture runs the *same deterministic code*, the JSON reproduces the Blender scene exactly — a captured export matched the committed `village.json` byte-for-byte.

9. **Web side**: Z-up (Blender) → Y-up (three.js) conversion; one `InstancedMesh` per (color, shade) bucket; palette JSON carries the exact hexes; ground-level actors become independently articulated assemblies (walk poses, flapping, ripples — *procedural visual animation, not a fluid simulation*, and say so). Validate: all exported blocks have positive dimensions, all corners fit the enclosure, TypeScript + production build pass — and record honestly what was NOT tested (e.g. "interactive browser behaviour has not been manually QA-tested").

10. **The one-shot agent prompt** that produced the whole thing is in `references/one_shot_agent_prompt.md`. Its load-bearing clauses: run heavy work on a dedicated workstation in a task-unique directory; discover the installed Blender version first; no external assets; integer-grid unit cubes with shared/batched geometry under an explicit object budget; one self-contained deterministic script; use the installed version's supported settings, "not obsolete ambient-occlusion properties"; success criteria include *visual inspection*, not just exit codes.

## LESSONS LEARNED

- Object count, not polygon count, was the bottleneck: batching by (group, palette, shade) is what makes tens of thousands of voxels cheap. 28k cubes as objects is a frozen UI; as 57 meshes it's nothing.
- Coincident faces don't just shimmer — at grazing angles they render as large black patches that read as "broken scene". The epsilon inset is cheaper than any merge-by-distance cleanup.
- Writing colors as hex then naively scaling in sRGB space produces dead, muddy shading. Do the linear conversion once at material creation.
- Deterministic seeds per pass let you regenerate the whole scene after any tweak and diff renders meaningfully. Non-determinism makes "did my fix help?" unanswerable.
- Export-by-replay beats .blend parsing because the generator is the single source of truth — the web scene can never drift from the Blender scene, it IS the Blender scene.
- Keep water/sky/overlay effects out of the static export and re-implement them natively on the web; baked sim geometry exports badly and animates worse.

## FAILURE CATALOG

| Symptom | Root cause | Fix |
| --- | --- | --- |
| Black patches on flat surfaces at some angles | Coplanar faces of adjacent cubes z-fighting | Deterministic epsilon inset: `min(dim)*.025` capped by `0.0015 + (count%17)*0.00009` |
| Blender unresponsive / export takes forever | Thousands of individual cube objects | Batch buckets keyed by (group, palette, shade); one `from_pydata` mesh per bucket (28k cells → ~57 objects) |
| Scene looks washed out / shades indistinguishable | Shade factors applied in sRGB without linearization | Convert each channel with the sRGB→linear transfer function before multiplying |
| Regenerating the scene changes everything, reviews impossible | Single unseeded (or re-seeded mid-run) RNG | Fixed seed per pass: build / detail / polish each reseed explicitly |
| Web viewer scene drifts from Blender original | Separate hand-ported web geometry | Export-by-replay: truncate generator before its build call, exec prefix, monkey-patch box()/person() to capture JSON |
| Old script fails on newer Blender (e.g. AO properties gone) | Settings written against a different version's API | Discover the installed Blender version first; use only its supported settings; state the version in outputs |
| "Done" scene has floating pieces / cropped focal features | Declared done on exit code, never inspected the render | Success criteria must include opening the PNG and checking framing, materials, floaters, occlusion, legibility |

## BEST PRACTICES

- Quarter-unit sub-blocks (faces, limbs, embroidery, garlands) keep the cubic language while reading as detail from the hero camera.
- Give every named camera a purpose (hero / craftsmanship / street life / market detail) and keep a turntable camera for motion review.
- Save the .blend in a clean material-preview camera view, nothing selected, overlays off — first-open impression matters.
- `scene_stats.json` per-group block counts double as a changelog: detail passes show up as new groups.
- When the composition mixes architectural periods or takes artistic license, label it: "an artistic inspired-by scene, not an archaeological reconstruction."




# voxel-diorama-blender — reference: one_shot_agent_prompt.md

> Source file: `sources/blender/blender-agent-skills/voxel-diorama-blender/references/one_shot_agent_prompt.md`


# One-shot agent prompt for a voxel diorama (battle-tested)

This prompt produced a complete, inspected, fixed, and delivered diorama in a
single autonomous run. The load-bearing clauses are the isolation, the object
budget, the determinism requirement, the version-awareness clause, and
success criteria that include LOOKING at the render.

```text
Build and render a polished <setting> voxel diorama in Blender on my
dedicated workstation. Complete the actual scene, render it, inspect the
image, and fix visible issues. Deliver the runnable Python source, editable
.blend, and final PNG. Make routine artistic decisions yourself and continue
until the result is verified.

Run all Blender processing in a task-unique directory with a separate
headless Blender process; do not interact with other sessions, projects, or
running GUI scenes. Discover the installed Blender executable and version
first. No external assets, paid services, or add-ons are needed.

Art direction: a handcrafted isometric voxel diorama with a roughly 64×64
ground plate. <Palette sentence: warm sandstone, terracotta, ochre and
saffron, muted green foliage, turquoise water, selective lapis details.>
Use small deliberate shade variations, warm directional light, soft shadows,
and a quiet background. Keep silhouettes crisp and the composition readable
at thumbnail size.

Include <the dominant structure>; <a separate water feature>; <market/life
elements>; <trees>; <creatures/vehicles>; <people>; <a river/edge condition>;
<housing and a perimeter>. <If mixing periods: describe it as an artistic
inspired-by scene, not an archaeological reconstruction.>

Construct the scene from integer-grid unit cubes. Use shared geometry or
batch visible voxel faces by material to keep the Blender object count below
8,000. A neutral presentation backdrop may be a plane. Write one
self-contained deterministic bpy script with clear component functions and
configurable output directory. It must run with `blender -b -P script.py`.
Use the installed Blender version's supported rendering settings, not
obsolete ambient-occlusion properties. Prefer EEVEE at 1024×1024; if another
renderer materially improves the result and works headlessly, explain the
change.

Success criteria: the script exits successfully, the .blend reopens, the PNG
exists, and visual inspection confirms no cropping, missing materials,
unintended floating pieces, obstructed focal features, or illegible
lighting. Show the final render and link the script and scene. Do not stop
after merely writing code or creating files.
```

Why each clause earns its place:

- "Discover the installed Blender executable and version first" — scripts
  written against a remembered API die on properties the installed version
  removed.
- "batch … to keep the object count below 8,000" — without an explicit
  budget the agent happily makes 20k objects and freezes the scene.
- "deterministic" — you cannot review or diff a scene that rerolls itself.
- "visual inspection confirms …" + "Do not stop after merely writing code" —
  the difference between a delivered diorama and an unrun script.

