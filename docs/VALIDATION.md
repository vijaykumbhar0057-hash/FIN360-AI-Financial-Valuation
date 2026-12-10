# Validation evidence — archived baseline

| Check | Original build |
|---|---:|
| Financial and structural checks | 227 passed / 0 failed |
| Core Python tests | 11 passed |
| Streamlit smoke test | 1 skipped in original build |
| SQL reports | 10 executed |
| Monte Carlo draws | 10,000 |
| SQLite tables / CSV exports | 23 / 23 |

The portfolio owner subsequently reported successful local installation, financial validation, Streamlit launch and Power BI save. This kit has no direct access to the local Windows test logs. Keep sanitized screenshots and rerun the original suite before claiming local verification. The CI syntax workflow does not rerun workbook-dependent tests.

## Walkthrough for an interview

1. Explain the base WACC and discounted post-reference-date FCFF.
2. Explain the SOTP investment bridge and avoid double counting stakes.
3. Compare the three scenarios and discuss the 10,000-draw distribution.
4. Explain why EPS accretion can differ from economic profit, and why LBO IRR, MOIC and DSCR measure different outcomes.
5. Show the SQL lineage and validation page, then disclose model assumptions.
