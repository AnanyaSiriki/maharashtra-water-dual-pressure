# S2 review: Ethanol water demand

Generated 2026-12-11T17:07:16. Output fingerprint `e57159ca78bbe14f`.

**Automatic review: PASSED** (7 pass, 1 warn, 0 fail)

| Check | Result | Detail |
| --- | --- | --- |
| every distillery district has climate data | PASS |  |
| ET0 within 1-10 mm/day | PASS |  |
| irrigation requirement >= 0 | PASS |  |
| cane-juice blue WF within 1/4x-4x of the published comparison range | PASS |  |
| framings kept separate (no summed 'total' quantity) | PASS |  |
| Layer B process water kept separate from Layer A | PASS |  |
| mass balance: district litres sum to the state 2025 total | PASS |  |
| molasses recovery | WARN | no sugar_mills table: D-01 value (0.040) not yet checked against Sugar Commissionerate data |

## Notes from the stage

- cane-juice blue WF (L/L), distillery districts: median 1615; published comparison range 2469-3630 (not inputs)
- crop panel ends 2022: irrigated-area ratio uses 2020-2022, not 2023-25
- small-denominator guard: sugarcane irrigated/production ratio replaced by the producer-weighted ratio (9.89e-03 ha/t) for ['Chandrapur', 'Ratnagiri', 'Thane'] (production < 3,000 t)
- net-new: NOT ESTIMATED for sugarcane; irrigated area is a state-share proxy (D-30), net_new framing shows 0
- net-new: NOT ESTIMATED for maize_kharif; irrigated area is a state-share proxy (D-30), net_new framing shows 0
- 65 distilleries: 2025 output estimated from capacity x days x utilisation
- no 2025 capacity for cane_juice: future cane_juice volume placed by total distillery capacity
- no 2025 capacity for fci_rice: future fci_rice volume placed by total distillery capacity
- no 2025 capacity for damaged_foodgrains: future damaged_foodgrains volume placed by total distillery capacity

## Outputs

- `outputs/S2/ethanol_demand.csv`
- `outputs/S2/ethanol_incremental.csv`
- `outputs/S2/ethanol_wf_by_district.csv`

## Human review (required before the next stage)

- [ ] Outlier districts in ethanol_wf_by_district.csv have a physical explanation.
- [ ] The net-new attribution (all excess area since 2018 counted as ethanol, an upper bound) is acceptable.
- [ ] The current feedstock mix computed from the distillery data looks right.

Record your decision:

```
python run_pipeline.py signoff S2 --name "YOUR NAME" --decision approve --note "what you checked"
```
Use `--decision reject` to block the stage; the note is kept in the record.
