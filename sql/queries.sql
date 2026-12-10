-- SQLite queries; run each statement or use run_sql.py.
-- 1. Scenario valuation and transaction dashboard
SELECT * FROM v_scenario_dashboard ORDER BY CASE scenario WHEN 'Bear' THEN 1 WHEN 'Base' THEN 2 ELSE 3 END;
-- 2. Actual/forecast income and margin (same denominator as historical ratios)
SELECT scenario,fiscal_year,total_income_cr,pat_cr,ROUND(100*pat_cr/NULLIF(total_income_cr,0),2) AS pat_margin_pct FROM financials ORDER BY scenario,fiscal_year;
-- 3. Probability-weighted valuation (scenario weights must sum to 1)
SELECT SUM(probability*sotp_price) AS weighted_price,SUM(probability) AS total_weight FROM valuation;
-- 4. Discounted forecast cash flows, excluding actual H1 FY27
SELECT scenario, SUM(pv_fcff_cr) AS pv_explicit_cr FROM dcf_flows GROUP BY scenario;
-- 5. Monte Carlo conditional probabilities
SELECT COUNT(*) AS runs,AVG(value_per_share) AS mean_price,AVG(CASE WHEN value_per_share >= (SELECT reference_price FROM risk_summary) THEN 1.0 ELSE 0.0 END) AS fraction_ge_reference,AVG(CASE WHEN h2_fcff_cr < 0 THEN 1.0 ELSE 0.0 END) AS fraction_negative_h2 FROM monte_carlo;
-- 6. Debt-service warning periods (illustrative covenant)
SELECT scenario,fiscal_year,dscr,leverage,cure_cr,covenant_status FROM lbo_forecast WHERE covenant_status <> 'PASS' ORDER BY scenario,fiscal_year;
-- 7. M&A earnings impact vs return on invested capital
SELECT scenario,fy28_eps_impact,fy29_roic,fy29_economic_profit_cr,max_cash_shortfall_cr FROM ma_deal;
-- 8. Quality failures (must be empty)
SELECT * FROM validation WHERE status <> 'PASS';
-- 9. Listed stake contributions
SELECT company,gross_value_cr,100*gross_value_cr/(SELECT SUM(gross_value_cr) FROM listed_stakes) AS contribution_pct FROM listed_stakes ORDER BY gross_value_cr DESC;
-- 10. Corrected LBO sponsor economics
SELECT scenario,initial_equity_cr,cures_cr,exit_proceeds_cr,irr,moic,warning_periods FROM lbo_deal ORDER BY irr;
