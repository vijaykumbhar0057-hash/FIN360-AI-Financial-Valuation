# Data dictionary

Money is INR crore (`_cr`), except explicit per-share fields. Rates are decimal fractions; IRR, ROIC and percentages must be formatted, not summed. `scenario` and `fiscal_year` are fact keys where present. Blank historic ratios are intentional.

| Table | Rows | Description |
|---|---:|---|
| validation | 227 | Actual vs expected checks |
| dim_scenario | 4 | Dim scenario |
| dim_year | 10 | Dim year |
| financials | 20 | Actual and full-year scenario financial statements |
| historical_ratios | 130 | Historical ratios |
| lineage | 870 | Forecast field to Excel cell mapping |
| dcf_flows | 15 | Post-reference-date FCFF and discounting |
| ma_forecast | 15 | Strategic M&A combined financials |
| lbo_forecast | 15 | Corrected sponsor buyout operating and debt schedules |
| valuation | 3 | Scenario terminal inputs and SOTP bridge |
| ma_deal | 3 | Ma deal |
| lbo_deal | 3 | Lbo deal |
| sponsor_cashflows | 30 | Sponsor cashflows |
| listed_stakes | 9 | Listed stakes |
| private_stakes | 2 | Private stakes |
| peers | 3 | Peers |
| sources | 9 | Sources |
| risk_inputs | 11 | Risk inputs |
| monte_carlo | 10000 | Frozen Stage 8 draws and valuation outcomes |
| risk_summary | 1 | Independently recomputed summary statistics |
| market_history | 61 | Market history |
| capital_cost | 1 | Capital cost |
| metadata | 1 | Source hash and extraction metadata |

## validation

| Field | SQLite type |
|---|---|
| check_name | TEXT |
| actual | REAL |
| expected | REAL |
| difference | REAL |
| tolerance | REAL |
| status | TEXT |

## dim_scenario

| Field | SQLite type |
|---|---|
| scenario | TEXT |
| sort_order | INTEGER |

## dim_year

| Field | SQLite type |
|---|---|
| fiscal_year | INTEGER |
| label | TEXT |
| year_end | TEXT |

## financials

| Field | SQLite type |
|---|---|
| scenario | TEXT |
| fiscal_year | INTEGER |
| period | TEXT |
| operating_revenue_cr | REAL |
| total_income_cr | REAL |
| ebitda_cr | REAL |
| ebit_cr | REAL |
| pat_cr | REAL |
| cfo_cr | REAL |
| cfi_cr | REAL |
| cff_cr | REAL |
| cash_cr | REAL |
| assets_cr | REAL |
| equity_cr | REAL |
| liabilities_cr | REAL |
| debt_cr | REAL |

## historical_ratios

| Field | SQLite type |
|---|---|
| fiscal_year | INTEGER |
| metric | TEXT |
| value | REAL |
| source_cell | TEXT |

## lineage

| Field | SQLite type |
|---|---|
| dataset | TEXT |
| record_key | TEXT |
| field | TEXT |
| sheet | TEXT |
| cell | TEXT |

## dcf_flows

| Field | SQLite type |
|---|---|
| scenario | TEXT |
| fiscal_year | INTEGER |
| period | TEXT |
| years | REAL |
| revenue_cr | REAL |
| ebit_cr | REAL |
| nopat_cr | REAL |
| da_cr | REAL |
| capex_signed_cr | REAL |
| lease_signed_cr | REAL |
| trade_wc_signed_cr | REAL |
| other_wc_signed_cr | REAL |
| fcff_cr | REAL |
| discount_factor | REAL |
| pv_fcff_cr | REAL |

## ma_forecast

| Field | SQLite type |
|---|---|
| scenario | TEXT |
| fiscal_year | INTEGER |
| period | TEXT |
| revenue_cr | REAL |
| pat_cr | REAL |
| standalone_eps | REAL |
| proforma_eps | REAL |
| eps_impact | REAL |
| cash_cr | REAL |
| assets_cr | REAL |
| liabilities_cr | REAL |
| equity_liabilities_cr | REAL |
| roic | REAL |
| economic_profit_cr | REAL |
| cash_shortfall_cr | REAL |

## lbo_forecast

| Field | SQLite type |
|---|---|
| scenario | TEXT |
| fiscal_year | INTEGER |
| period | TEXT |
| covenant_status | TEXT |
| revenue_cr | REAL |
| ebitda_cr | REAL |
| ltm_ebitda_cr | REAL |
| pat_cr | REAL |
| cfo_cr | REAL |
| cfi_cr | REAL |
| cff_cr | REAL |
| cash_cr | REAL |
| debt_cr | REAL |
| senior_debt_cr | REAL |
| junior_debt_cr | REAL |
| interest_cr | REAL |
| cure_cr | REAL |
| assets_cr | REAL |
| equity_cr | REAL |
| liabilities_cr | REAL |
| leverage | REAL |
| cfads_cr | REAL |
| debt_service_cr | REAL |
| dscr | REAL |
| exit_proceeds_cr | REAL |
| moic | REAL |

## valuation

| Field | SQLite type |
|---|---|
| scenario | TEXT |
| reference_price | REAL |
| shares_cr | REAL |
| wacc | REAL |
| tax | REAL |
| growth | REAL |
| roic | REAL |
| terminal_nopat_cr | REAL |
| operating_ev_cr | REAL |
| net_bridge_cr | REAL |
| listed_cr | REAL |
| private_cr | REAL |
| residual_cr | REAL |
| other_net_cr | REAL |
| dcf_price | REAL |
| sotp_price | REAL |
| comps_price | REAL |
| probability | REAL |

## ma_deal

| Field | SQLite type |
|---|---|
| scenario | TEXT |
| purchase_cr | REAL |
| goodwill_cr | REAL |
| debt_cr | REAL |
| fy28_eps_impact | REAL |
| fy29_roic | REAL |
| fy29_economic_profit_cr | REAL |
| max_cash_shortfall_cr | REAL |

## lbo_deal

| Field | SQLite type |
|---|---|
| scenario | TEXT |
| purchase_cr | REAL |
| entry_ebitda_cr | REAL |
| entry_multiple | REAL |
| initial_equity_cr | REAL |
| cures_cr | REAL |
| capital_cr | REAL |
| exit_proceeds_cr | REAL |
| irr | REAL |
| moic | REAL |
| hurdle | REAL |
| dscr_min | REAL |
| warning_periods | INTEGER |
| entry_leverage | REAL |
| exit_multiple | REAL |
| exit_debt_cr | REAL |

## sponsor_cashflows

| Field | SQLite type |
|---|---|
| scenario | TEXT |
| elapsed_years | REAL |
| cashflow_cr | REAL |

## listed_stakes

| Field | SQLite type |
|---|---|
| company | TEXT |
| shares | REAL |
| ownership | REAL |
| share_price | REAL |
| gross_value_cr | REAL |
| book_proxy_cr | REAL |
| source | TEXT |

## private_stakes

| Field | SQLite type |
|---|---|
| company | TEXT |
| reference_equity_cr | REAL |
| ownership_proxy | REAL |
| gross_stake_cr | REAL |
| book_proxy_cr | REAL |

## peers

| Field | SQLite type |
|---|---|
| company | TEXT |
| price | REAL |
| market_cap_cr | REAL |
| pe | REAL |
| pb | REAL |
| ev_ebitda | REAL |
| ev_ebit | REAL |
| forward_pe | REAL |
| forward_ev_ebitda | REAL |
| forward_ev_ebit | REAL |

## sources

| Field | SQLite type |
|---|---|
| source_id | TEXT |
| source | TEXT |
| evidence | TEXT |
| url | TEXT |

## risk_inputs

| Field | SQLite type |
|---|---|
| driver | TEXT |
| mean | REAL |
| stddev | REAL |
| minimum | REAL |
| maximum | REAL |
| factor_loading | REAL |

## monte_carlo

| Field | SQLite type |
|---|---|
| run_id | INTEGER |
| growth_shock | REAL |
| margin_shock | REAL |
| capex_factor | REAL |
| wacc | REAL |
| terminal_growth | REAL |
| terminal_roic | REAL |
| listed_factor | REAL |
| listed_discount | REAL |
| private_factor | REAL |
| private_discount | REAL |
| receivable_days | REAL |
| h2_fcff_cr | REAL |
| pv_explicit_cr | REAL |
| pv_terminal_cr | REAL |
| net_bridge_cr | REAL |
| value_per_share | REAL |

## risk_summary

| Field | SQLite type |
|---|---|
| runs | INTEGER |
| mean | REAL |
| median | REAL |
| sd | REAL |
| p5 | REAL |
| p25 | REAL |
| p75 | REAL |
| p95 | REAL |
| fraction_ge_reference | REAL |
| fraction_negative_h2 | REAL |
| reference_price | REAL |

## market_history

| Field | SQLite type |
|---|---|
| observation | INTEGER |
| stock_price | REAL |
| index_value | REAL |
| stock_return | REAL |
| market_return | REAL |

## capital_cost

| Field | SQLite type |
|---|---|
| beta | REAL |
| risk_free | REAL |
| erp | REAL |
| cost_equity | REAL |
| regression_wacc | REAL |
| industry_wacc | REAL |
| reference_price | REAL |

## metadata

| Field | SQLite type |
|---|---|
| source_file | TEXT |
| sha256 | TEXT |
| reference_date | TEXT |
| generated_utc | TEXT |
| worksheet_count | INTEGER |
| formula_count | INTEGER |
| checks | INTEGER |
| failures | INTEGER |
| scope | TEXT |