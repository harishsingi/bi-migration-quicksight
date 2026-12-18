# BI Migration to QuickSight Toolkit

Dashboard inventory, complexity scoring, wave planning, visual
mapping, and parity validation for migrating legacy Tableau and Qlik
dashboards to Amazon QuickSight, as a dependency-light local runner
with a validation and quarantine gate.

Built from hands-on BI migration work leading a Tableau/Qlik to
QuickSight migration, where the hard part was never redrawing a chart:
it was knowing which dashboards were worth rebuilding, in what order,
what would not translate, and how to prove the rebuilt numbers matched
the legacy ones before anyone cut over.

## Pipeline at a glance

```
synthetic inventory -> validation -> quarantine (with reasons)
each dashboard -> complexity score + band -> retire or migrate
migrate -> visual mapping (unsupported named) -> wave by band + usage -> effort points
rebuilt sample -> legacy vs rebuilt totals -> parity pass / warn / fail within tolerance
```

## What it does

- **Inventory first** - a deterministic synthetic inventory of 48
  legacy dashboards across sales, operations, finance, customer,
  product and people domains, with visuals, calculated fields, data
  sources, usage and criticality.
- **Complexity, not vibes** - a 0-100 score from visual count,
  calculated fields, data sources, custom SQL, row-level security and
  unsupported visuals, banded low / medium / high.
- **Retire is a valid outcome** - low-usage, non-critical dashboards
  are marked retire instead of being rebuilt by default.
- **Visual mapping with the gaps named** - each legacy visual maps to
  a target visual; custom extensions and set actions map to nothing
  and are listed as unsupported, with their complexity counted.
- **Wave planning** - migrants are ordered low band first, then by
  usage, and filled into waves of a configured capacity, with effort
  points summed per plan.
- **Parity validation** - legacy and rebuilt row counts and metric
  totals are compared with warn and fail tolerances from config; a
  missing metric on either side fails.
- **Validation and quarantine** - duplicate ids, missing names,
  unknown source tools, empty visual lists and missing datasets are
  quarantined with reasons; a quarantine-rate gate can fail the run.

## Quick start

```bash
pip install -e .
python -m bi_migration plan
python -m bi_migration parity
pytest -q
```

## Layout

```
config/migration.json            tolerances, retire threshold, wave capacity
examples/inventory.json          two hand-written inventory rows
src/bi_migration/
  config.py                      typed config loading
  inventory.py                   deterministic synthetic inventory
  validation.py                  inventory validation and quarantine
  mapping.py                     visual and calculated-field mapping
  planning.py                    complexity, disposition, waves, effort
  parity.py                      legacy vs rebuilt totals comparison
  pipeline.py                    validate -> plan -> parity sample
  cli.py                         plan / parity entry point
tests/                           pytest suite (11 tests)
docs/design.md                   contract, guardrails, stated limits
```

## Design choices

- **Prove parity on totals, not screenshots.** A rebuilt dashboard
  that looks right and totals wrong is wrong.
- **Name what will not translate.** Unsupported visuals are planned
  work, not surprises found during the rebuild.
- **Usage decides the order.** High-usage, low-complexity dashboards
  go first, so most viewers land on the new tool early.
- **No silent drops.** Quarantined rows are counted, reasoned, gated.

Synthetic data only. No real dashboards, credentials, or proprietary code.
