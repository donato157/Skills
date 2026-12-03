# SOURCE-PROVENANCE.md

## Supplied sources retained

| Source pack | Supplied content retained | License in supplied ZIP | Use in this project |
|---|---:|---|---|
| EL4CTEO/roblox-skills | 23 technical skills, references/docs where present | MIT | Canonical Roblox technical/API skills for Codex |
| EL4CTEO/roblox-assistant-skills | 23 flattened Markdown files | Generated from EL4CTEO Roblox skills; source MIT license retained from technical pack | Long-form ChatGPT reference format, not additional skills |
| AshExplained/roblox-skills | 40 workflow/production skills | MIT | Roblox lifecycle, combat workflow, UX, production, liveops, release |
| EL4CTEO/blender-skills | 28 specialist skills, scripts, references, shared helper | MIT | Upstream Blender 5.2+/5.3 methodology; scripts unverified for 3.3 |
| blender-agent-skills | 5 specialized workflow skills and references | MIT | Conditional Blender workflows; inspect version/tools before use |
| gamedev-skills/awesome-gamedev-agent-skills | 14 generic disciplines + 2 workflows selected from supplied `main` snapshot | Apache-2.0 | Engine-neutral design principles and selected workflows |

## Versions and duplicate handling

- Two supplied `roblox-assistant-skills` ZIPs have the same SHA-256 and are exact archive duplicates. One copy is retained.
- Three supplied EL4CTEO `roblox-skills` technical ZIPs have the same SHA-256 and are exact archive duplicates. One copy is retained.
- The AshExplained 40-skill pack is a separate source and is not a duplicate of the EL4CTEO 23-skill technical pack.
- The Awesome GameDev `main` and `2.0.0` ZIPs contain 293 common files: 167 are byte-identical and 126 differ; `main` contains 2 additional sponsor assets. The supplied `main` snapshot is selected for the 16 relevant cross-engine references. The 2.0.0 archive is not loaded alongside it.
- The Awesome GameDev archive advertises 79 skills plus its router; the ZIP contains 80 `SKILL.md` files including the router. Only 16 relevant generic discipline/workflow skills are retained in the active project library.
- The eight Roblox-specific skills in Awesome GameDev are not loaded because their technical ownership overlaps the EL4CTEO Roblox pack; the simulator economy skill is also outside the current superhero brawler scope.
- The Blender specialist pack explicitly requires Blender 5.2 LTS or newer and says it was verified on 5.3. The separate five-skill Blender agent pack does not state a minimum Blender version in its supplied README.
- The 23-file Roblox Assistant edition is a flattened format of the EL4CTEO technical set, not 23 new tasks. It is included for convenient ChatGPT reading; canonical Agent Skills remain the Codex technical source.

## Attribution and license handling

Original LICENSE files are preserved in `licenses/` and alongside the retained source trees. The project adapters/router/compatibility documents were authored for this user's project. Do not remove upstream copyright/license notices when redistributing or modifying upstream files.

## Validation limits

- ZIP inputs were integrity-checked before assembly.
- Source directories and Markdown files were statically inspected and catalogued.
- Blender compatibility was statically reviewed against Blender 3.3 API documentation and the upstream source's explicit Blender 5.2+/5.3 requirements.
- No Blender 3.3 executable was available during assembly. No upstream Blender script is claimed to have been ported or runtime-tested.
- No Roblox Studio Play test was run during assembly.
