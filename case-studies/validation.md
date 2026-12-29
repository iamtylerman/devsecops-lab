# Case study · validating an AI-assisted extraction

I used AI assistance to turn private reporting logic into a portable evidence reader, draft tests and documentation, and review the proposed Git tree. The main engineering risk was a plausible-looking result that counted the wrong thing.

## Independent checks

1. **Preserve the baseline.** Recompute aggregate results using the original accounting workflow. Compare both directions and identify the subset associated with reviewed retirements.
2. **Rebuild independently.** Run the extracted reader over the same two local snapshots with private identity mappings kept outside Git. Require agreement with the original totals and verify the evidence digests against the reporting service.
3. **Test counterexamples.** Change only severity, duplicate a logical identity, remove a pod result, change the architecture and alter a receipt. Verify that the reader carries findings forward or rejects evidence as appropriate.
4. **Exercise the failure path.** Feed an older run and an incorrect receipt into the collector. Confirm that the last verified metric file is unchanged.
5. **Check publication boundaries.** Inspect the allowlisted index, scan its exact export, verify the signed commit and scan reachable history before publication.

## What I learned

An automated test that generates both a snapshot and its receipt can exercise the interface, but it can reproduce the same bug on both sides. The independent stored receipt provides a stronger check. Even a matching digest cannot validate the operator's retirement decision. That is why comparisons require reviewed differences in logical image identity.

A second failure mode is a tool reporting success after inspecting no files. I supply explicit Ansible file paths to lint and check the processed file count. A syntax pass still says nothing about a remote host's current permissions. The public Linux playbook has not been executed on live nodes during this release.
