# S5 review: Stress and hotspots

Generated 2026-12-11T17:07:21. Output fingerprint `331f6358ea118c52`.

**Automatic review: PASSED** (9 pass, 1 warn, 0 fail)

| Check | Result | Detail |
| --- | --- | --- |
| thresholds read from config | PASS |  |
| zero/negative headroom flagged, never divided | PASS |  |
| every ethanol hotspot meets both conditions at 0.025 | PASS |  |
| every data-centre hotspot meets both conditions at 0.025 | PASS |  |
| every ethanol hotspot meets both conditions at 0.05 | PASS |  |
| every data-centre hotspot meets both conditions at 0.05 | PASS |  |
| every ethanol hotspot meets both conditions at 0.1 | PASS |  |
| every data-centre hotspot meets both conditions at 0.1 | PASS |  |
| results at all three thresholds | PASS |  |
| municipal supply year | WARN | 4 cities have no data for some stress years; latest year used |

## Outputs

- `outputs/S5/ethanol_isr.csv`
- `outputs/S5/dc_isr.csv`
- `outputs/S5/overlap.csv`

## Human review (required before the next stage)

- [ ] The hotspot districts and clusters make sense on the ground.
- [ ] The overlap result (RQ3) is what the data show, whichever way it falls.

Record your decision:

```
python run_pipeline.py signoff S5 --name "YOUR NAME" --decision approve --note "what you checked"
```
Use `--decision reject` to block the stage; the note is kept in the record.
