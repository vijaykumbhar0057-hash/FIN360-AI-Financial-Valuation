# FIN360 AI | Financial Intelligence & Valuation

**Portfolio project · MBA Finance · Vijay Kumbhar**

A financial modelling and analytics project connecting Excel, Python, SQLite, Streamlit and Power BI. The retrospective case study uses Mahindra & Mahindra, with hypothetical transaction analysis involving Automotive Axles. Reference date: 30 September 2026. The purpose is to explain valuation drivers, scenario risk and transaction economics, not to provide a live price or investment recommendation.

## What the project demonstrates

| Workstream | Capability |
|---|---|
| Financial analysis | Statements, ratios, operating forecasts and scenario analysis |
| Valuation | WACC, FCFF, DCF, SOTP, reverse DCF and comparable valuation |
| Quantitative risk | 10,000 Monte Carlo simulations and sensitivity analysis |
| Transaction advisory | Hypothetical M&A, EPS accretion, LBO IRR, MOIC and debt coverage |
| Analytics engineering | Read-only Excel extraction, relational SQL, 23 CSV exports and interactive reporting |

## Architecture

```mermaid
flowchart LR
  A[Excel Stage 11 master] --> B[Python extraction and reconciliation]
  B --> C[(SQLite and CSV exports)]
  C --> D[SQL reports]
  C --> E[Streamlit]
  C --> F[Power BI]
  B --> G[Valuation and simulation tests]
```

[Architecture and implementation details](docs/ARCHITECTURE.md) · [Validation and results](docs/VALIDATION.md) · [Data dictionary](docs/data_dictionary.md)

## Selected baseline results

| Model output | Value |
|---|---:|
| Bear DCF-SOTP / share | ₹1,519.65 |
| Base DCF-SOTP / share | ₹2,249.90 |
| Bull DCF-SOTP / share | ₹3,135.82 |
| Probability-weighted valuation / share | ₹2,288.82 |
| Monte Carlo median / share | ₹2,244.78 |
| Corrected hypothetical Base LBO IRR | 14.27% |
| Hypothetical Base LBO MOIC | 1.82x |

These are historical scenario estimates based on the corrected workbook, not present-day fair-value claims.

## Demo

![Desktop launcher build preview](docs/screenshots/launcher-build-preview.png)

*Launcher preview rendered in the original build environment; the Windows dashboard screenshots are added separately.* See [screenshot checklist](docs/SCREENSHOTS.md) for the actual application and Power BI report captures.

## Run locally

This source-only portfolio intentionally excludes financial workbooks and output data. Use the complete original FIN360 installation for a full demonstration. From CMD on the installed Windows system:

```bat
cd /d C:\FIN360_AI\FIN360_AI_Stage12
.venv\Scripts\python.exe pipeline.py
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe run_sql.py
.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8511
```

Stop the existing launcher-managed app before running these commands. Open the saved Power BI report in the local installation. Full setup and data refresh: [original guide](docs/original_setup.md). For source-only verification: `python tools/check_source.py`.

## Scope & limitations

Historical source lineage is inherited from the workbook; no live feed, no trained AI model in this module. Selected financial identities are independently recalculated, not every Excel formula. Transaction assumptions are hypothetical. Native Windows execution and Power BI opening were reported by the portfolio owner; build-environment test results are documented separately. [Publication policy](docs/PUBLISHING.md).
