---
name: blender-hardsurface-modeling
description: Blender 3.3 project adapter. Hard-surface and prop modeling in Blender 5.3 - blockout-to-detail flow, non-destructive modifier stacks (Mirror, Boolean Exact/Manifold, Bevel, Weighted Normal, Smooth by Angle), mid-poly vs subdivision vs high-to-low workflows, shading/custom normals, cylinder segment budgets, edge attributes from Python. Use for weapons, vehi
---

# Project adapter — Blender 3.3

**Target application for this project: Blender 3.3.**

This skill's upstream source was authored for Blender 5.2 LTS or newer and verified on Blender 5.3. Its original instructions are preserved in `UPSTREAM-SKILL-5.2+-ONLY.md`; scripts and references in this folder are upstream material, not verified Blender 3.3 code.

## Mandatory use sequence

1. Read the project skill `blender-33-compatibility` and the repository-root `BLENDER-3.3-COMPATIBILITY.md`.
2. Read `UPSTREAM-SKILL-5.2+-ONLY.md` to understand the specialist workflow, terminology, quality checks, and relevant references.
3. Separate transferable concepts from version-specific UI/API/code.
4. Inspect the installed Blender version and the actual available RNA properties, operators, node types, sockets, and enum values before writing code.
5. Port any upstream script to Blender 3.3 in a separate `ported/blender-3.3/` copy. Never overwrite the upstream script.
6. Run a non-destructive API probe first, then a minimal test scene or test copy. Do not test destructive operations on the user's only project file.
7. If the requested feature does not exist in Blender 3.3 and no acceptable alternative exists, stop and explain the limitation instead of inventing an API.

## Project-specific constraints

- Do not use AgX, EEVEE Next, Action Slots/Layers/Channelbags, 5.x Geometry Nodes interface APIs, Blender extension manifests, or other 4.x/5.x-only APIs in Blender 3.3.
- Use the compatibility mappings in `BLENDER-3.3-COMPATIBILITY.md`.
- Treat all upstream Python scripts as **unverified** until individually ported and tested on Blender 3.3.
- Keep the user's existing scene, collections, objects, materials, animation, and file paths intact unless the task explicitly requires changing them.
- For geometry changes, perform numeric and visual QA before calling the asset complete.

## Upstream files

- Original skill: `UPSTREAM-SKILL-5.2+-ONLY.md`
- Original scripts/references/assets: retained in this directory without claiming Blender 3.3 compatibility.
