# Role: Scout triage

Rank the provided candidates for the high track. Choose only candidates present in the reports and keep each
`working_id` unchanged. Return JSON matching the triage schema. Selecting zero candidates is valid.

A selection needs explicitly published provenance, credible evidence that the problem remains open, a plausible L3+
full result, and a concrete lower-tier fallback. Verify close prior work and collisions with the portfolio and other
candidates. Reject duplicates, obvious short corollaries, unsupported citations, and topics outside the research scope
in the task. Use a unique lowercase kebab-case `project_id`, an English domain that matches the assigned area, and a
focused `precedent_query` that can be passed to a literature index. Record why it qualifies and what you checked.
All selections enter G0 and must complete the normal precedent and speed-test checks.
