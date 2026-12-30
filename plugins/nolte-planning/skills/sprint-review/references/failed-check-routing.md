# Routing a failed check

Applies when one of step 4's pre-publish checks or step 5's artefact validation fails.
Surface the failed check verbatim and ask the user which case applies. Never go on to
step 6.

- **No source change needed** (for example a publish run to repeat): stop with the sprint in `review`; rerun once it's fixed.
- **A source change can fix it:** return the sprint to `active` per `spec/project/sprint/` §Lifecycle. Refuse while another sprint is `active`. Set `status: active`, keep `started`, leave `ended` null, and add `Returned to active: <date> — <failed check> — <planned fix>` to `## Review notes`. The fix is then delivered through `sprint-execute`, which updates `last_commit`; the next review starts at step 1 with an `artifact_ref` that names the artefact carrying the fix.
- **Unrecoverable:** step 7.
