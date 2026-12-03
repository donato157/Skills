---
name: blender-33-compatibility
description: Mandatory compatibility gate for every Blender task in this project. Prevents Blender 4.x/5.x APIs and scripts from being used directly in Blender 3.3; probes, maps, ports, and verifies version-specific features.
---

# Blender 3.3 compatibility gate

This project uses Blender 3.3. At the start of a Blender objective, read (or reuse already loaded) the repository-root `BLENDER-3.3-COMPATIBILITY.md`.

Rules:
1. Probe the actual Blender executable/session; do not rely only on memory or a skill's stated version.
2. The `blender-skills` upstream pack requires Blender 5.2 LTS+ and was verified on 5.3. Its scripts are not approved for direct execution in 3.3.
3. Read the selected specialist's `UPSTREAM-SKILL-5.2+-ONLY.md`, but treat it as methodology and reference material, not as a 3.3 API specification.
4. Inspect every API, property, operator, node type, socket, enum, and add-on dependency used by code.
5. Port into a separate `ported/blender-3.3/` copy. Do not edit the upstream original.
6. Use capability checks and actual RNA introspection. Do not silently substitute a feature with different semantics.
7. If the feature is absent, propose a real 3.3 alternative or report that it cannot be done in 3.3.
8. No destructive operations without a backup and a clearly scoped target.
9. Report whether validation was static, a probe, a minimal test scene, or a full user-project test. Never claim an unrun test passed.

Reuse the verified compatibility context for subsequent steps in the same Blender session and file. Re-probe when the session, file, version, or relevant capability changes, and inspect each new API before use. Do not repeat an identical probe or screenshot solely because a follow-up or MCP result arrived.
