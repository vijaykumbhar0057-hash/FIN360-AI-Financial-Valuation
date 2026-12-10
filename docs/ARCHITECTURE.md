# Financial intelligence architecture

The pipeline reads cached values from the 83-sheet corrected Stage 11 workbook (13,276 formulas in the archived input), using `workbook.py`. `analytics.py` and `simulation.py` recompute selected valuation and simulation metrics. `pipeline.py` creates 23 relational tables and CSV exports; `dashboard.py` and `app.py` query the data. `run_sql.py` executes ten financial reports. Power BI consumes the same CSVs using DAX, while `offline.py` generates an offline snapshot.

| Layer | Main files | Responsibility |
|---|---|---|
| Extract | workbook.py | Read XLSX ZIP/XML and cached values |
| Transform | analytics.py, simulation.py, pipeline.py | Financial models and reconciliation |
| Storage | pipeline.py, sql/queries.sql | SQLite and SQL reporting |
| Presentation | app.py, dashboard.py, powerbi/ | Streamlit and Power BI definitions |
| Quality | tests/, tools/check_source.py | Full local tests; portable syntax check |

Use scenario and year keys; never add values across alternative scenarios or sum ratios. Historical statements, forecasts and fixed base-case Monte Carlo outputs are separate. Source updates require Excel recalculation, saved caches and refreshed simulation inputs before rerunning the pipeline. The local original archive is needed for full execution.
