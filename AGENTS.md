# USDM working agreement

Read HANDOFF-README.md and changed evidence first. Use the Project Handoff and Continuation Playbook v2.1 and Master Software Development Roadmap v2.0. Reconcile changed assumptions, implement a coherent batch, then make an evidence-based release decision. Keep develop recoverable. Use a feature branch for substantial changes, integrate passing scope, preserve tests and retire merged branches. Record corrections and remaining risks once.

Keep vendor files, private data, licensed media and credentials outside Git. Use a licensed isolated reference installation, disposable test data and supported interfaces. Do not bypass access controls. Label simulation and inference. Update the parity matrix and handoff when results change. Avoid repeating unchanged checks or requesting routine approval. Never promote an engineering build solely from browser results.

## Progress tracking

Use [Cove Booth issue #1](https://github.com/villartadh/COVEBOOTH-DEVELOPMENT/issues/1) as the living development checklist. Read it alongside the handoff when resuming work. After each meaningful change, test result, blocker or release decision, fetch the latest issue body and update it in place. Preserve user edits and unrelated tasks. Check verified items, leave unfinished work unchecked, and reopen regressed items. Link the relevant commit and CI run. Keep the next action current and add newly discovered work. Keep manual field results distinct from automation. Never post private reports or vendor materials. Verify the saved issue. If GitHub is unavailable, record the pending update in the handoff and reconcile it on the next connected turn.
