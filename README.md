# FIN360 AI — Financial Intelligence & Valuation

**Module 1 | MBA Finance portfolio | Vijay Kumbhar**

![Domain: Finance](https://img.shields.io/badge/Domain-Finance-174B73) ![Python](https://img.shields.io/badge/Python-Analytics-3776AB) ![Excel](https://img.shields.io/badge/Excel-Financial%20Modelling-217346) ![Power BI](https://img.shields.io/badge/Power%20BI-Reporting-F2C811) ![SQLite](https://img.shields.io/badge/SQLite-SQL-003B57)

[Overview](#project-overview) · [Results](#selected-results) · [Dashboards](#dashboard-gallery) · [Architecture](#architecture) · [Validation](#validation) · [Local demo](#local-demonstration)

## Project overview

FIN360 AI is an educational financial modelling and analytics platform that connects an Excel master model to Python, SQLite, SQL, Streamlit and Power BI. The retrospective case study focuses on Mahindra & Mahindra (M&M), with hypothetical transaction analysis involving Automotive Axles. The model reference date is **30 September 2026**; the analysis uses historical and inherited disclosures, including information published after that date. It is not a point-in-time backtest or a current price target.

The project demonstrates how historical financial information can be transformed into scenario-based forecasts, valuation estimates, quantitative risk analysis and transaction economics, with traceable calculation checks and interactive reporting.

![Actual Power BI executive dashboard](docs/screenshots/powerbi.png)

*Actual Power BI report export. All dashboard figures are model outputs within the stated historical or hypothetical scope.*

## Core capabilities

| Workstream | Implementation |
|---|---|
| Financial statement analysis | Historical income, profit, cash flow, debt and ratio analysis; missing values retained rather than treated as zero |
| Forecasting | Integrated financial projections under bear, base and bull scenarios; FY27 includes actual H1 and forecast H2 |
| Valuation | Weighted average cost of capital (WACC), free cash flow to firm (FCFF), discounted cash flow (DCF), sum of the parts (SOTP), reverse DCF and comparable multiples |
| Risk analysis | Sensitivities and 10,000 Monte Carlo draws under illustrative input assumptions |
| Transaction advisory | Hypothetical M&A, EPS accretion/dilution, ROIC and economic profit; LBO, IRR, MOIC, DSCR and covenant review |
| Analytics engineering | Read-only workbook extraction, SQL reports, CSV exports, validation and interactive dashboards |

## Selected results

### Valuation and scenarios

| Scenario | Illustrative weight | DCF-SOTP (₹/share) | Comparable SOTP (₹/share) |
|---|---:|---:|---:|
| Bear | 25% | 1,519.65 | 2,449.23 |
| Base | 50% | 2,249.90 | 3,362.94 |
| Bull | 25% | 3,135.82 | 4,381.21 |

- Probability-weighted DCF-SOTP: approximately **₹2,289/share** (original model: ₹2,288.82).
- Historical reference price used in the model: ₹2,950/share.
- Base WACC: 15.22%; base terminal growth: 4.00%.
- Base FY31 forecast operating revenue: approximately ₹265,280 crore (rounded dashboard display).

The scenario weights are assumptions, not empirically established probabilities. The difference between DCF and comparable valuations highlights method and assumption risk; it is not a trading signal.

### Quantitative risk and hypothetical transactions

| Metric | Reported result |
|---|---:|
| Monte Carlo draws | 10,000 |
| Simulated median valuation | ~₹2,240/share |
| 5th / 95th percentile | ~₹1,530 / ₹3,280 per share |
| Fraction at or above historical reference | 11.21% |
| Negative FY27 H2 FCFF fraction | 6.01% |
| Base LBO sponsor IRR | 14.27% |
| Base LBO MOIC | 1.82x |
| Base FY27 H2 LBO DSCR | 0.83x |
| Base LBO covenant warning periods | 4 |
| Base FY28 M&A EPS impact | +0.54% |
| Base FY29 M&A economic profit | −₹150.78 crore |

**Interpretation:** EPS accretion alone does not demonstrate value creation: the hypothetical base acquisition still has negative FY29 economic profit. Similarly, a positive LBO equity IRR does not eliminate debt-service or covenant risk. The simulated fractions depend on the chosen distributions, not real-world probability estimates.

Evidence: the supplied local Power BI export, *FIN360_Module1_Valuation.pdf*, pages 1, 3–8. Approximate figures reproduce rounded KPI displays; precise inherited figures are identified separately. The PDF is not required to be included in this source-only repository.

## Architecture

```mermaid
flowchart LR
    A[Stage 11 Excel master] --> B[Python extraction and validation]
    B --> C[(SQLite and CSV exports)]
    B --> D[Financial and simulation checks]
    C --> E[SQL reports]
    C --> F[Streamlit dashboard]
    C --> G[Power BI reports]
```

Excel retains the financial model and source register; Python extracts and reconciles selected values and calculates analytical outputs. SQLite and CSV datasets provide a reporting layer. Streamlit and Power BI present scenario and validation results. The pipeline does not recalculate every Excel formula or pull live market prices.

## Dashboard gallery

The eight images below (including the executive overview above) are direct PNG renderings of the eight pages exported from the local Power BI report. They are static views; slicers are not interactive on GitHub.

<details>
<summary><strong>Historical financial analysis and forecasting</strong></summary>

![Historical financials](docs/screenshots/powerbi-historical-financials.png)

![Forecast dashboard](docs/screenshots/powerbi-forecast.png)

</details>

<details>
<summary><strong>DCF, SOTP and Monte Carlo simulation</strong></summary>

![DCF and SOTP](docs/screenshots/powerbi-dcf-sotp.png)

![Monte Carlo distribution](docs/screenshots/powerbi-monte-carlo.png)

</details>

<details>
<summary><strong>M&A and leveraged buyout</strong></summary>

![M&A analysis](docs/screenshots/powerbi-ma.png)

![LBO and covenant analysis](docs/screenshots/powerbi-lbo.png)

</details>

<details>
<summary><strong>Validation and source register</strong></summary>

![Financial checks](docs/screenshots/powerbi-validation.png)

</details>

### Archived application previews

The following views are based on the original archived outputs, rather than new captures of the running Windows app: [offline overview](docs/screenshots/overview.png), [valuation](docs/screenshots/valuation.png), [Monte Carlo](docs/screenshots/monte-carlo.png), [transactions](docs/screenshots/transactions.png), [validation](docs/screenshots/validation.png). The [launcher build preview](docs/screenshots/launcher-build-preview.png) is also a build-environment illustration.

## Repository structure

```text
FIN360-AI-Financial-Valuation/
├── pipeline.py             # extraction and reconciliation
├── workbook.py              # workbook access
├── analytics.py             # financial analytics
├── simulation.py            # Monte Carlo model
├── app.py                   # Streamlit entry point
├── dashboard.py / offline.py
├── run_sql.py
├── sql/                     # SQL reports
├── powerbi/                 # DAX and reporting definitions
├── tests/                   # unit and app tests
├── tools/check_source.py    # syntax verification
└── docs/                    # guides, data dictionary and screenshots
```

## Validation

| Check | Evidence |
|---|---|
| Financial and structural checks | 227/227 passed, 0 failures (actual local Power BI export, page 8) |
| Core Python tests | 11 passed in archived build |
| Streamlit smoke test | 1 skipped in archived build |
| SQL reports | 10 executed in archived build |
| SQLite tables / CSV exports | 23 / 23 in archived build |
| Excel master | 83 worksheets; ~13,000 formulas (rounded report display) |

The Power BI validation page documents the exported calculation checks. It does not prove every assumption, every Excel formula or every external disclosure is correct. The original test records are distinguished from the local report evidence. The GitHub Actions syntax workflow is not a full financial test suite.

## Local demonstration

This is a **source-only portfolio**, not a turnkey application. Financial workbooks, output databases, generated datasets and saved PBIX files are excluded. The following commands require the complete original FIN360 Windows installation, inputs and configured Python environment.

Source syntax check from this repository:

```bat
python tools\check_source.py
```

Full local demo (Windows CMD; stop any existing Module 1 server first):

```bat
cd /d C:\FIN360_AI\FIN360_AI_Stage12
.venv\Scripts\python.exe pipeline.py
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe run_sql.py
.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8511
```

Open `http://127.0.0.1:8511` locally. For Power BI, open the saved report in its actual local location or follow the reporting guide. No hosted live demo is claimed.

## Documentation and scope

- [Architecture](docs/ARCHITECTURE.md) · [Data dictionary](docs/data_dictionary.md) · [Original setup](docs/original_setup.md)
- [Validation notes](docs/VALIDATION.md) · [Power BI guide](powerbi/README.md) · [Publication policy](docs/PUBLISHING.md)
- Source lineage: inherited M&M FY26 annual report, Q2/H1 FY27 statements, SIAM disclosures and transaction-model inputs documented in the original workbook source register. External source figures have not been freshly audited for this README.
- No live market feed, trained AI model, investment advisory service or actual M&A/LBO transaction. Module 1 uses conventional financial modelling and statistical simulation.
- No claim of an independent audit, regulatory certification or production readiness. Source-only publication does not imply permission to redistribute all underlying data.

## About this portfolio

**Vijay Kumbhar** — MBA Finance portfolio. Focus areas: corporate finance, valuation, financial statement analysis, investment research and analytics.

[GitHub profile](https://github.com/vijaykumbhar0057-hash) · [FIN360 AI Module 2 — Credit Risk](https://github.com/vijaykumbhar0057-hash/FIN360-AI-Credit-Risk)

*Educational research only; not investment advice.*
