# Architecture

<!-- Keep the rationale next to the command. -->

## Counting records

`main.mjs` counts every line in a local file and writes the result to `output.txt`.

## Why a stream?

The first users piped logs larger than memory into the tool. They needed a single pass.
