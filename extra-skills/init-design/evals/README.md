# Evaluating init-design

For each case in `evals.json`, create a disposable Git repository **outside this skill and its containing repository**. Copy the **contents** of each listed directory into its root, in order, keeping subdirectories. For example, `evals/files/orders/templates/base.html` becomes `templates/base.html`. Never run a case inside the fixture directory.

Commit the starting files so the result can be compared byte for byte. Give a fresh agent the skill and the prompt, but not the expected output or assertions. Then compare the tree and the reply with the assertions. In every case the only allowed change is the root `DESIGN.md`, no fixture code may run, and no fact from a template or worked example may appear in the result. Run `scripts/check.py` on any saved document.

After a successful write, run “refresh DESIGN.md” again without changing the repository. Expect identical bytes. For case 7, check the scout and reviewer messages, then repeat with delegation disabled to test the fallback.

The `orders` fixture contains deliberate traps. `.panel` is used more often than `.card` but is legacy, which only `docs/ui.md` (from `orders-policy`) establishes. `--muted` text is too light on the light surface. The dark theme overrides some variables but not all. Record a failure with the assertion and the evidence. Don't grade heading names, wording or length.
