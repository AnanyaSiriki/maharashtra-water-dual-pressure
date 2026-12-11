# S0 review: Configuration check

Generated 2026-12-07T20:21:19. Output fingerprint `0bae0dc8e9b678cc`.

**Automatic review: PASSED** (8 pass, 1 warn, 0 fail)

| Check | Result | Detail |
| --- | --- | --- |
| scenarios define e20_hold and higher_blend | PASS |  |
| feedstock scenarios defined | PASS |  |
| data-centre scenarios low/mid/high defined | PASS |  |
| cane_heavy shares sum to 1 | PASS |  |
| zero_diversion shares sum to 1 | PASS |  |
| grain_pivot shares sum to 1 | PASS |  |
| no required parameter is blocked | PASS | all required parameters usable |
| optional parameters blocked | WARN | 4 (e.g. indirect water inputs); those parts will be skipped |
| config/ committed (frozen) | PASS |  |

## Notes from the stage

- method defaults status: default_pending_signoff

## Outputs

- `outputs/S0/blocked_parameters.csv`

## Human review (required before the next stage)

- [ ] The scenarios, thresholds and method defaults in config/ are the ones you pre-registered.
- [ ] Every approval in config/approvals.yaml has a basis you would defend to a reviewer.

Record your decision:

```
python run_pipeline.py signoff S0 --name "YOUR NAME" --decision approve --note "what you checked"
```
Use `--decision reject` to block the stage; the note is kept in the record.
