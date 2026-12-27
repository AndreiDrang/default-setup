# Vendored upstream validator

`validate.py` in this directory is an unmodified copy of the official
`okf-generate` validator from the Open Knowledge Format repository.

- Upstream file: <https://github.com/open-knowledge-format/open-knowledge-format/blob/dfef2d1572aba0f9a1b7d305f6cf02836b62cce1/skills/okf-generate/scripts/validate.py>
- Upstream repository: <https://github.com/open-knowledge-format/open-knowledge-format>
- Pinned commit: `dfef2d1572aba0f9a1b7d305f6cf02836b62cce1` (SPEC.md v0.3)
- sha256 of the pinned `validate.py`:
  `7f92df7d6a2118a5b7e5c388aa97de48f6ad31b942abc9e2fc7d344830661f49`
- License: Apache-2.0 — see `LICENSE` in this directory (upstream `LICENSE.md`,
  unmodified).

## Rules

- Never edit `validate.py` locally. It must stay byte-for-byte identical to the
  pinned upstream file; `okf_validate.py` and the test suite verify the sha256.
- Local bundle checks that the upstream script does not cover live one level up
  in `../okf_validate.py`, not here.

## Update steps

1. Choose the upstream commit to pin (usually the newest commit that matches the
   SPEC version the skill targets). Record it below and in the docs.
2. Download `skills/okf-generate/scripts/validate.py` from that commit **raw**
   (no editor re-wrapping) and overwrite this directory's `validate.py`.
3. Refresh `LICENSE` from the same commit if it changed upstream.
4. Recompute and update the sha256 here and in
   `tests/scripts/test_okf_knowledge_skill.py`.
5. Run `okf_validate.py --bundle <bundle>` on a known-good bundle and read the
   full findings list: new codes may need new local checks, and renamed codes
   may break consumers of the report. Update `../okf_validate.py` and the
   checklist docs if the split between upstream and local checks moved.
6. Commit the vendored file, `LICENSE`, `UPSTREAM.md` and any script or doc
   adjustments in one change so the pin is never ambiguous.
