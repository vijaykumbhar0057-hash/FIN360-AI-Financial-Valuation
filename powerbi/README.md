# Power BI Desktop build guide

The project includes real CSV files, 26 DAX measure definitions and a theme, not a `.pbix` file. Power BI Desktop must be used on Windows to author and validate the report.

1. Open Power BI Desktop → Home → Get data → Text/CSV. Import the named CSVs from `data/output`. Rename each query to its filename stem. Use UTF-8; numeric fields are decimal numbers, fiscal_year/run_id whole numbers, scenario text. Do not automatically sum valuation prices, IRR, MOIC, percentages, closing balance or debt. Set `dim_year[year_end]` to Date.
2. Load `dim_scenario`, `dim_year`, `financials`, `valuation`, `dcf_flows`, `ma_deal`, `ma_forecast`, `lbo_deal`, `lbo_forecast`, `sponsor_cashflows`, `monte_carlo`, `risk_summary`, `validation`, `peers`, `listed_stakes`, `private_stakes`, `sources` and optionally `historical_ratios`, `risk_inputs`, `capital_cost`, `market_history`, `metadata`, `lineage`.
3. Model view: one-to-many, single-direction from dim_scenario[scenario] to scenario on financials, valuation, dcf_flows, ma_deal, ma_forecast, lbo_deal, lbo_forecast and sponsor_cashflows (Power BI may suggest 1:1 for the 3-row tables; set 1:* manually). From dim_year[fiscal_year] to fiscal_year on financials, dcf_flows, ma_forecast, lbo_forecast, historical_ratios. Do not link Monte Carlo runs to the scenario dimension: the runs are a fixed base-case snapshot. Do not join fact tables directly. No date relationship to final deal valuations.
4. Sort dim_scenario[scenario] by sort_order. Import `theme.json` using View → Themes → Browse for themes. Add each measure from `measures.dax` individually (copy only one name = expression at a time, not the comments). Set rate measures to Percentage (values are already decimal fractions).
5. Make the report pages below. For financial/DCF/M&A/LBO pages, choose a single scenario and use fiscal year on axes. For FY31 cards choose FY2031 in a visual-level filter. FY27 DCF and LBO are H2 only; full fiscal year financials include actual H1. The valuation comparison chart uses all 3 scenarios, so do not impose a single scenario slicer on that visual.

| Page | Visuals / field mapping |
|---|---|
| Executive | Cards DCF SOTP, Comparable SOTP, Reference Price, LBO IRR; clustered bar valuation[scenario] vs SOTP/comps/reference fields (use measures); separate Weighted SOTP card |
| Financials | Lines dim_year[label] vs Revenue Cr, PAT Cr, CFO Cr; table cash, assets, equity, debt and balance difference; separate historical Actual view |
| Valuation | DCF explicit cash flow column chart by year, peer forward EV/EBITDA table, listed gross value bar, investment bridge matrix |
| Quant risk | Cards MC Mean, MC Median, MC P5, MC P95, MC Fraction Above Reference; create numeric bins (250 INR) on monte_carlo[value_per_share], column chart count of run_id by bins; scatter wacc vs value_per_share (use run_id as details) |
| M&A | Cards MA EPS Impact, MA ROIC; lines fiscal year vs standalone_eps, proforma_eps; matrix economic_profit_cr and cash_shortfall_cr |
| LBO | Cards LBO IRR, LBO MOIC, LBO Cure Cr; line senior/junior debt by FY, DSCR by FY with constant 1.25 reference line; covenant status table |
| Quality | Validation Failures card, validation detail, sources and metadata tables |

6. Reconciliation: Base FY31 revenue 265282.64 Cr; DCF-SOTP 2249.90; comparable 3362.94; weighted 2288.82; MC runs 10000, median 2244.78, P5 1534.77, P95 3279.72; corrected LBO IRR 14.27%, MOIC 1.82; validation failures 0. These are historical baseline checks, not targets to force.
7. Save as `FIN360_AI.pbix`. After refreshing Excel and rerunning Python, click Home → Refresh. If the folder moves, use Data source settings to update file paths. The CSVs are imported snapshots, not a live connection.

Official help: https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-relationships-understand and https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-quickstart-learn-dax-basics and https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-excel-stunning-report
