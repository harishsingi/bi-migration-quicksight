# Design

## Contract
Input is a dashboard inventory: one row per legacy dashboard with its
source tool, visuals, calculated fields, data sources, usage, and
whether it uses custom SQL or row-level security. Output is a migration
plan (disposition, complexity, wave, effort, unsupported visuals), not
a promise that any single dashboard will rebuild in a fixed time.

## Guardrails
- Low-usage, non-critical dashboards are marked retire, not migrated by
  default. Migrating everything is how migration programmes stall.
- Unsupported visuals are named in the plan, never silently dropped.
  A dashboard with one is still planned, with the extra complexity
  counted.
- Parity is checked on totals, not screenshots: row counts and metric
  totals must agree within the configured tolerance before cutover.
- Quarantined inventory rows are counted with reasons and gated.

## Limits
- Effort points are a relative sizing aid from complexity, not a
  calendar estimate.
- The local parity sample is synthetic and deterministic; a real
  programme runs the same comparison against live legacy and rebuilt
  extracts.
- Dataset and security work is flagged, not designed here: custom SQL
  and row-level security each need their own rebuild pattern.
