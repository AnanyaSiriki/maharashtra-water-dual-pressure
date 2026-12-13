# S7 review: Outputs

Generated 2026-12-13T16:54:23. Output fingerprint `34df41f454777f4a`.

**Automatic review: PASSED** (5 pass, 0 warn, 0 fail)

| Check | Result | Detail |
| --- | --- | --- |
| every figure exists and is not empty | PASS |  |
| results tables exist and have rows | PASS |  |
| every number points to its source file | PASS |  |
| synthetic inputs -> outputs stamped NOT FOR PUBLICATION | PASS |  |
| results/numbers.json identical to outputs/S7/numbers.json | PASS |  |

## Notes from the stage

- 641 numbers written; publishable = True

## Outputs

- `outputs/S7/fig2_ethanol_by_framing.png`
- `outputs/S7/fig3_datacentre_scenarios.png`
- `outputs/S7/fig4_ethanol_isr_normal_vs_drought.png`
- `outputs/S7/fig6_sobol_eth.png`
- `outputs/S7/fig6_sobol_dc.png`
- `outputs/S7/fig5_ethanol_hotspot_map.png`
- `outputs/S7/fig5b_hotspot_frequency_map.png`
- `outputs/S7/fig7_overlap_map.png`
- `outputs/S7/numbers.json`
- `results/numbers.json`
- `results/tables/table1_ethanol_incremental_mcm.csv`
- `results/tables/table2_datacentre_mld.csv`
- `results/tables/table3_ethanol_hotspot_counts.csv`
- `results/tables/table4_datacentre_isr.csv`
- `results/tables/table5_overlap.csv`
- `results/tables/table6_sobol.csv`

## Human review (required before the next stage)

- [ ] Each figure shows what its caption will claim.
- [ ] numbers.json holds every number the Results section needs.

Record your decision:

```
python run_pipeline.py signoff S7 --name "YOUR NAME" --decision approve --note "what you checked"
```
Use `--decision reject` to block the stage; the note is kept in the record.
