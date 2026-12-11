# S3 review: Data-centre water demand

Generated 2026-12-11T17:07:18. Output fingerprint `20dbf24d0362a1d6`.

**Automatic review: PASSED** (6 pass, 1 warn, 0 fail)

| Check | Result | Detail |
| --- | --- | --- |
| known-value test: 100 MW, full load, WUE 0.833 L/kWh -> 2.0 MLD | PASS |  |
| capacity never falls between snapshots within a scenario | PASS |  |
| Low <= Mid <= High at every snapshot | PASS |  |
| High scenario within the target path (2035 IT load) | PASS |  |
| direct and indirect reported separately | PASS |  |
| calibration sample | WARN | only 1 facility with a declared-water figure: calibration is a single-point check, not a fleet validation |
| calibration within 0.5x-2x for most facilities | PASS |  |

## Notes from the stage

- calibration: 1 facilities, modelled/declared median 0.89, range 0.89-0.89
- 2 facility-load capacities converted to IT load with PUE 1.56
- indirect water not located: no grid_plants table
- calibration comparator = declared potable + treated-sewage KLD (cooling make-up is met from treated sewage); potable-only ratio and municipal-allocation ratio reported separately, not scored

## Outputs

- `outputs/S3/dc_direct.csv`
- `outputs/S3/dc_incremental.csv`
- `outputs/S3/dc_capacity_gw.csv`
- `outputs/S3/dc_calibration.csv`
- `outputs/S3/dc_indirect.csv`

## Human review (required before the next stage)

- [ ] The calibration ratios are acceptable, or WUE needs revisiting.
- [ ] The high-scenario capacity path and its cluster allocation are sensible.

Record your decision:

```
python run_pipeline.py signoff S3 --name "YOUR NAME" --decision approve --note "what you checked"
```
Use `--decision reject` to block the stage; the note is kept in the record.
