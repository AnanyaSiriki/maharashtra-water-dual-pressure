# S6 review: Uncertainty and sensitivity

Generated 2026-12-13T16:24:26. Output fingerprint `b493321b9333fb8c`.

**Automatic review: PASSED** (7 pass, 0 warn, 0 fail)

| Check | Result | Detail |
| --- | --- | --- |
| factor ranges are ordered low <= mode <= high | PASS |  |
| eth: first-order <= total index (within sampling error) | PASS |  |
| eth: indices converged (full vs half sample, max diff <= 0.1) | PASS | max diff 0.008 |
| dc: first-order <= total index (within sampling error) | PASS |  |
| dc: indices converged (full vs half sample, max diff <= 0.1) | PASS | max diff 0.010 |
| ethanol_total_inc_mcm: deterministic run inside the 1-99% MC range | PASS |  |
| dc_total_inc_mld: deterministic run inside the 1-99% MC range | PASS |  |

## Notes from the stage

- 5000 LHS draws; Sobol base 512; output year 2030

## Outputs

- `outputs/S6/eth_hotspot_frequency.csv`
- `outputs/S6/dc_hotspot_frequency.csv`
- `outputs/S6/eth_sobol.csv`
- `outputs/S6/dc_sobol.csv`
- `outputs/S6/factors.csv`
- `outputs/S6/summary.json`
