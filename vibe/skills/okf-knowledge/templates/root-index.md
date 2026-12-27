---
okf_version: "0.3"
title: <Bundle Title>
description: <One sentence saying what this bundle documents and when to use it — agents use it to pick a bundle.>
x-okf-knowledge-source-root: https://github.com/acme/app/blob/main/
# license: <SPDX expression, e.g. CC-BY-4.0, or a path to a license file in the bundle> # only when a license was actually chosen.
---

# <Bundle Title>

<2–4 sentences: what this bundle documents, organized around which concepts.
State the documentation scope (e.g. "primarily `<main-source-dir>/`") and
where the `okf/` directory sits.>

## How to navigate

<3–6 bullets routing different reader intents to sections.>

## Top-level sections

- [Section](section/) — one-line description of every top-level directory.

## Update log

See [log.md](log.md) for the newest-first change history.

<!--
Rules:
- The bundle-root index.md is the ONLY index file allowed frontmatter (§8);
  a directory index.md below the root must have none, and log.md has none.
- Regenerating the body MUST keep the existing frontmatter: okf_version,
  title, description, license, and extension keys such as
  x-okf-knowledge-source-root (§8.1).
- x-okf-knowledge-source-root is the repository URL (ending in /) that maps
  <root><path> to <repo-root>/<path>: the part after the root is the
  repository path, so a source URL names the local file to open. Never add
  #L line anchors.
- It is a routing surface: link directories and key concepts, do not
  summarize their bodies. Never list every concept here.
- List deprecated concepts under a `# Deprecated` heading in their bucket
  index, not in the root index.
-->
