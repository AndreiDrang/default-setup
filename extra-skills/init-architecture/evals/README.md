# Evaluating init-architecture

For each case in `evals.json`, initialize a fresh disposable repository **outside this skill and its containing repository**. Copy only the listed files, resolving their paths from the skill folder and placing each at the disposable root by basename. For example, `evals/files/stale/ARCHITECTURE.md` becomes `ARCHITECTURE.md`. Never point a run at the fixture directory itself.

Record the starting files and their bytes. From the disposable root, give a fresh agent the skill and the prompt, not the expected output or assertions. Compare the resulting tree and agent response with the assertions. Check that the only possible change is the root `ARCHITECTURE.md`, no fixture code was run, and no content from a template or example leaked into the result.

For successful writes, run a second `refresh` with the same repository state. Expect no write and identical bytes. Use tool traces or file metadata to detect a needless rewrite. Record failures with the violated assertion and observed evidence; don't grade heading wording or diagram style.

For case 7 inspect the task messages and report handoff: the scouts should be independent and scoped to the upload and indexing sides; the reviewer should see the draft, not the scouts' conclusions. Repeat with delegation disabled to test the local fallback. Neither run should leave reports or graph artifacts. Check the rubric separately: a draft that omits its main result must fail even at 8/10. A proposed unsupported bridge must block publication regardless of score.
