# Roblox + Blender Integrated Skills Library

This private repository is the shared reference hub for the Roblox superhero game and its Blender 3.3 asset pipeline.

## Start here

- [Project skill router](SKILLS-ROUTER.md) — selects the smallest non-redundant skill set for each task.
- [Skills catalog](SKILLS-CATALOG.md) — index of the retained specialties.
- [Blender 3.3 compatibility guide](BLENDER-3.3-COMPATIBILITY.md) — mandatory version gate; do not run Blender 5.2+/5.3 scripts directly in Blender 3.3.
- [Project instructions](PROJECT-INSTRUCTIONS.md) — instructions for the ChatGPT Project.
- [Audit report](AUDIT-REPORT.md) — integration decisions and validation limits.
- [Source provenance](SOURCE-PROVENANCE.md) — upstream sources and licenses.

## Full library archive

The integrated ZIP belongs at:

`releases/Roblox-Blender-Integrated-Skills-Library-v1.0.zip`

The GitHub connector available in this ChatGPT session can create and edit UTF-8 text files and Git blobs, but it does not expose a direct binary-file upload action for a local ZIP. The archive therefore still needs to be uploaded through GitHub's web interface (Add file → Upload files) or GitHub Desktop. Once uploaded, this repository can be used to fetch the archive and its individual text files.

## Blender 3.3 safety

The upstream Blender specialist pack requires Blender 5.2 LTS+ and was verified on 5.3. Its source instructions are retained as reference material only. All implementation must pass the Blender 3.3 compatibility guide and be ported/tested before execution.

## License

See the `licenses/` directory after the full archive is uploaded. Preserve all upstream license and attribution notices.
