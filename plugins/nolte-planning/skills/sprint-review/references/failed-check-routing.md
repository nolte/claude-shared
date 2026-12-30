# Routing a failed check

Applies when the value verifier (step 3), a pre-publish check or the publish run (step 4),
or the artefact validation (step 5) fails. Surface the failed check verbatim and ask
the user which case applies. Never go on to step 6.

- **No source change needed** (for example a publish run to repeat): stop with the sprint in `review`; rerun once it's fixed.
- **`artifact_ref` names an unpublished version that isn't the one to release** (a merge during `review` can change the draft's version): when a published release already contains `last_commit`, propose that release and go to step 5; otherwise propose the open draft's version and repeat the pre-publish checks. Write the corrected reference once the user confirms. Never rewrite a reference to a published artefact this way.
- **A source change can fix it:** return the sprint to `active` per `spec/project/sprint/` §Lifecycle. Refuse while another sprint is `active`. Set `status: active`, keep `started`, leave `ended` null, and add `Returned to active: <date> — <failed check> — <planned fix>` to `## Review notes`. The fix is then delivered through `sprint-execute`, which updates `last_commit`; the next review starts at step 1 with an `artifact_ref` that names the artefact carrying the fix.
- **Unrecoverable:** step 7.
