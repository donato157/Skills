# Roblox + Blender Integrated Skills Library

This private repository is the shared reference hub for the Roblox superhero game and its Blender 3.3 asset pipeline.

## Available now

- [Project skill router](SKILLS-ROUTER.md) — selects the smallest non-redundant skill set for each task.
- [Skills catalog](SKILLS-CATALOG.md) — index of retained specialties.
- [Blender 3.3 compatibility guide](BLENDER-3.3-COMPATIBILITY.md) — mandatory version gate; never run Blender 5.2+/5.3 scripts directly in Blender 3.3.
- [Project instructions](PROJECT-INSTRUCTIONS.md) — instructions for the ChatGPT Project.
- [Audit report](AUDIT-REPORT.md) — integration decisions and validation limits.
- [Source provenance](SOURCE-PROVENANCE.md) — upstream sources and licenses.
- [Example skill: roblox-game-systems](skills/roblox-game-systems/SKILL.md).

## Important: library upload is not complete yet

The repository currently contains the routing/catalog/compatibility documents and one example skill. **The full skill collection and ZIP archive have not been uploaded yet.**

The GitHub connector in this ChatGPT session can create and edit UTF-8 text files and Git blobs, but it does not expose a direct binary upload action for a local ZIP. It can read individual Markdown files from the repository, but it cannot unpack a ZIP stored there.

For ChatGPT to consult the full library through GitHub, upload the extracted text files and references—not just the ZIP. The ZIP can also be kept as a backup/install package.

## Complete the upload

Use GitHub Desktop (recommended):

1. Download and extract `Roblox-Blender-Integrated-Skills-Library-v1.0.zip`.
2. Clone `donato157/Skills` with GitHub Desktop.
3. Copy the extracted package contents into the cloned repository, merging the existing root documents rather than deleting them.
4. Ensure these folders are included:
   - `CHATGPT-SOURCES/`
   - `sources/`
   - `codex/.agents/skills/`
   - `codex/optional/`
   - `licenses/`
   - `tools/`
5. Include the root project files: `SKILLS-ROUTER.md`, `SKILLS-CATALOG.md`, `BLENDER-3.3-COMPATIBILITY.md`, `PROJECT-INSTRUCTIONS.md`, `AUDIT-REPORT.md`, `SOURCE-PROVENANCE.md`, `README.md`, and `manifest.json`.
6. Optionally store the original archive at `releases/Roblox-Blender-Integrated-Skills-Library-v1.0.zip`.
7. Commit and push to `main`.

After that, the ChatGPT GitHub connector can fetch individual `SKILL.md` and reference files by path. The archive itself remains useful for backup and Codex installation.

## Blender 3.3 safety

The upstream Blender specialist pack requires Blender 5.2 LTS+ and was verified on 5.3. Its source instructions are retained as reference material only. All implementation must pass the Blender 3.3 compatibility guide and be ported/tested before execution.

## License

Preserve all upstream license and attribution notices in the `licenses/` directory and source trees.
