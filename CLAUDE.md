# AI coding handoff

Before changing this repository, read **[PROJECT_STATUS.md](PROJECT_STATUS.md)**. It is the authoritative continuity checkpoint for work across conversations and agents.

Then read, as relevant:
- `docs/ENGINE_IMPLEMENTATION_PLAN.md` — approved architecture, implementation decisions and history.
- `docs/DASHBOARD_PARITY_AUDIT.md` — parity work against the immutable Japan 2026 reference.

Operating rules:
1. Verify current `main` HEAD and latest GitHub Actions before relying on any status claim.
2. Follow the authoritative current checkpoint in `PROJECT_STATUS.md`; older dated entries are historical unless independently re-verified.
3. Continue autonomously on clear engineering tasks. Do not ask the owner to repeat decisions already recorded.
4. Preserve Master Trip Schema 1.0, canonical data separation, immutable Japan reference fixtures, and the independent dashboard/A4 renderers.
5. Never overwrite published Seoul output or legacy `trip.json` without explicit release approval.
6. Do not invent hotels, bookings, prices, weather, payment/provider states or transport facts that are absent from canonical data.
7. Distinguish implemented, automated-tested, visually-reviewed and device-verified. A passing CI run is not a visual review.
8. After each meaningful work unit, update `PROJECT_STATUS.md` with exact commit SHAs, workflow run IDs/results, artifact IDs/review state and the next concrete action. Update the parity audit and implementation plan when relevant.
9. Keep documentation-only commits distinct from application-code validation and Pages deployment.
10. Batch all source/test changes for one logical task into a single commit (or the fewest practical commits). Each push touching `engine/**` triggers CI; avoid rapid one-file commits that create overlapping runs and notification bursts. The validation workflow uses concurrency cancellation to keep only the latest in-progress main-branch run.

If a conversation or session ends unexpectedly, resume from the current checkpoint in `PROJECT_STATUS.md`; do not restart the architecture or repeat completed work.
