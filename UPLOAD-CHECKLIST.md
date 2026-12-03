# Upload checklist

The GitHub repository is connected and readable. The text-based router and compatibility documents are already committed.

The full library is **not yet in the repository**. To make all skills readable through the GitHub connector:

1. Download the integrated ZIP from the ChatGPT conversation and extract it.
2. Clone `donato157/Skills` using GitHub Desktop.
3. Copy the extracted package's `CHATGPT-SOURCES`, `sources`, `codex/.agents/skills`, `codex/optional`, `licenses`, and `tools` folders into the clone.
4. Merge root Markdown/JSON files with the ones already committed; do not delete the existing router, catalog, compatibility guide, project instructions, audit, provenance, or README.
5. Keep the original ZIP in `releases/` if desired. A ZIP is a backup, not the format the GitHub connector reads for skill consultation.
6. Commit and push to `main`.

Once pushed, the assistant can use the router/catalog to locate an individual skill and fetch its Markdown file and references directly from GitHub.
