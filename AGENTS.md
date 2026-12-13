# Agent instructions

Before changing this repository, read [PROJECT_STATUS.md](PROJECT_STATUS.md). It is the primary continuation checkpoint and records current verified state, guardrails and next actions.

Then consult:
- `docs/ENGINE_IMPLEMENTATION_PLAN.md` for approved architecture and decision history.
- `docs/DASHBOARD_PARITY_AUDIT.md` for Japan-reference dashboard parity work.

Rules:
- Verify the live `main` HEAD and GitHub Actions status before relying on checkpoint claims.
- Continue from the checkpoint's Next actions; do not reopen approved decisions without a concrete reason.
- Keep Japan 2026 reference fixtures immutable.
- Never replace published Seoul output or legacy `trip.json` without explicit owner approval.
- Do not infer bookings, payment status, provider data or other missing trip facts.
- Label implementation, automated tests, visual inspection and real-device verification separately.
- Update `PROJECT_STATUS.md` after every meaningful work unit with exact commit SHA, CI result, evidence level and next action.
