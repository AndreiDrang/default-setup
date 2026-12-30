# DESIGN.md

## Overview

Guidance for changing the job status page: one narrow column of monospace text, without scripts or decoration.

## Components

- `status.html` holds the page and its styles. `server.py` fills the list.
- A failed job starts with the word “Failed:” in red. Keep the word; color alone isn't enough.
- If nothing failed, the list says “All jobs finished.” Never leave it empty.

## When unsure

Keep plain HTML in the same column. Ask before adding a script, a second color or another page.
