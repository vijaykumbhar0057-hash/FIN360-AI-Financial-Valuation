# FIN360 AI — Module 1 / Stage 12
**Financial intelligence automation | M&M and Automotive Axles | September 30, 2026 retrospective model**

This is a local, reproducible portfolio project based on the **corrected Stage 11 master workbook**. It contains the original workbook and research PDF, a Python extraction/validation pipeline, a SQLite analytics database, 23 CSVs, ten SQL examples, a Streamlit app, a browser-only preview, and a Power BI build kit. It is not a live market terminal or a trained AI system. All transaction cases are hypothetical.

## 1. Quick start on Windows (beginner)

1. Download and extract the ZIP to a normal folder (e.g. `C:\FIN360_AI_Stage12`). Do not run programs inside the ZIP. Keep folder structure intact.
2. Install **64-bit Python 3.11 or 3.12** from https://www.python.org/downloads/windows/ (check Add Python to PATH, if offered). Internet is required to install packages. Power BI Desktop is optional, download from https://www.microsoft.com/en-us/download/details.aspx?id=58494 or Microsoft Store. Excel is needed only to edit/recalculate the master workbook.
3. Double-click `setup_windows.bat`. It creates a private Python environment, installs requirements, rebuilds the data and runs automated tests. Inspect the console for errors.
4. Double-click `start_dashboard.bat`. Open `http://127.0.0.1:8501` if your browser does not open automatically. Keep the console open. Ctrl+C stops the server. This app binds only to your local computer in the supplied launcher.
5. In the left sidebar select Bear, Base or Bull and choose a workspace. The risk page is a fixed base-case simulation regardless of the scenario selector.

You can open `docs/offline_dashboard.html` directly in a browser without installing Python. It is an interactive **snapshot**, not the Streamlit application. The exported SQLite database and CSVs are also ready to use without rerunning the pipeline.

### Manual commands in Command Prompt

Open the extracted folder in Explorer, type `cmd` in its address bar and press Enter. Then:

```bat
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe pipeline.py
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe run_sql.py
.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

If Python 3.12 is installed instead, change `py -3.11` to `py -3.12`. If `py` is not found, use `python -m venv .venv`. To use only the data pipeline without UI dependencies, install `requirements-core.txt` instead. The SQLite module comes with Python. No separate database server, API key or paid cloud subscription is needed. Stop Streamlit before refreshing files on Windows to avoid file locks.

## 2. How the system works

```
Stage 11 XLSX (83 sheets, saved formula caches)
      │ read-only XLSX ZIP/XML extraction (workbook.py)
      ▼
Mapping + calculations (pipeline.py, analytics.py, simulation.py)
      │ fail if validations disagree
      ▼
SQLite (23 tables + scenario view) + 23 typed CSV exports + manifest
      ├── SQL examples (run_sql.py)
      ├── Streamlit local dashboards (app.py + dashboard.py)
      └── Power BI Desktop (CSV import + DAX + theme)
```

**Extract** means read data; **transform** means change spreadsheet cells into consistent tables and calculate derived measures; **load** means save them in a database. SQL selects rows, groups records and joins tables. A Streamlit app is a Python program that serves interactive controls in a web browser. DAX is Power BI's measure language.

`workbook.py` uses Python's standard ZIP and XML libraries, so it reads numeric Excel formula *caches*, not formulas themselves. The original workbook remains the financial source of truth; Python independently recomputes selected financial calculations. Source fields and workbook cell provenance for forecast tables are in `lineage.csv`; other mappings are explicit in `pipeline.py`. The source register is inherited from Stage 11, not a new external audit. No online prices are fetched.

## 3. Financial calculation walkthrough

| Concept | Formula and example |
|---|---|
| Net profit margin | PAT / total income (FY26 ~10.39%). Do not divide by operating revenue when comparing with the historical margin metric. |
| Beta | Sample covariance of 60 stock and index price returns / sample variance of index returns = 1.0493. Each return = current price / previous price − 1. |
| Cost of equity | 7.18% + 1.0493 × 7% = 14.53%. |
| WACC | Equity weight × cost of equity + debt weight × 7.95% × (1−25%); 14.50% company regression WACC; 15.22% industry proxy used by operating DCF. |
| FCFF | EBIT × (1−tax) + D&A − cash capex − noncash lease additions − changes in operating net assets. H2 FY27 base FCFF = 3,991.51 Cr. |
| Present value | FCFF / (1+WACC)^t, first t=0.5, then 1.5, 2.5, 3.5, 4.5. Do not discount H1 already realized. |
| Terminal value | FY31 NOPAT × (1+g) × (1−g/ROIC) / (WACC−g). Discount terminal value at 4.5 years. WACC and ROIC must exceed growth. |
| DCF-SOTP | (Operating EV + revised investment bridge) / gross issued shares (Cr) = (152,961.71 + 126,820.18) / 124.3528831 = ₹2,249.90. Avoid adding original investment book values twice. |
| Scenario weighting | 25% × 1,519.65 + 50% × 2,249.90 + 25% × 3,135.82 = ₹2,288.82 (unrounded inputs). |
| Monte Carlo | Generate correlated normal shocks with a common factor, clip to bounds, calculate FCFF and SOTP for each draw. 10,000 draws; seed 3602026. Median ₹2,244.78. Fraction ≥ ₹2,950 = 1,121/10,000. |
| EPS accretion | Pro forma EPS / standalone EPS − 1. FY28 base ~0.54%. EPS accretion does not guarantee positive economic profit. |
| DSCR | CFADS / scheduled interest and principal. Base H2 FY27 ~0.83x after correction; 1.25x illustrative threshold. |
| MOIC | Sponsor exit proceeds / total contributed equity = 3,967.65/2,180.48 ≈1.82x. |
| IRR | Solve for r where sum(CF_t/(1+r)^t) = 0, using semiannual timing. Corrected base result 14.27% (not Stage 10's original 14.46%). |

`analytics.py` provides the DCF and IRR functions. `simulation.py` retains the earlier valuation overlay; `analytics.simulate` reads the risk input means, bounds, loadings, seed and run count from Stage 11 and uses that engine. Stage 8 uses a 365-day convention and fixed base operating overlay; changing the days convention is not supported. The pipeline compares regenerated simulations with the workbook's stored runs to avoid silently publishing a stale snapshot.

## 4. SQL and Power BI

`python run_sql.py` executes ten tested examples. `data/output/fin360.sqlite` is the database; open with any SQLite viewer if desired. `sql/queries.sql` includes queries for weighted valuation, downside frequency, covenant warnings, balance/financial performance and transaction results. `v_scenario_dashboard` joins summary data by scenario, never across unrelated periods.

For Power BI, follow `powerbi/README.md`. It provides the exact table names, relationships, DAX measures, page layout and baseline reconciliation. Use the `powerbi/theme.json` file. The project does **not** contain a native `.pbix` or claim Power BI was executed in the build environment. Avoid summing ratios, valuations, closing balances or multiple scenarios. Separate Actual from forecast; use a single scenario for financial cards.

## 5. Updating data without breaking the project

1. Retain an untouched backup of `data/source/FIN360_AI_Stage_11_Research_Master.xlsx`. Use Excel Desktop to change permitted assumptions, fully recalculate (Ctrl+Alt+F9) and save; close Excel before rebuilding.
2. The provided mapping expects the exact Stage 11 sheet layout, and the baseline workbook checks expect its saved simulation snapshot. Do not insert rows or change worksheet names. Many historical validation checks use fixed expected values. Updating operating/risk assumptions requires regenerating the Stage 8 stored simulation and reconciling baseline checks in Excel before the pipeline will accept them. The app valuation sliders are the easiest safe way to explore WACC, growth and ROIC without changing the source.
3. Close Streamlit and any database/CSV file locks, then run `refresh_data.bat` or `python pipeline.py`. The pipeline validates all selected calculations before publishing outputs. On validation failure it raises an error and retains the last successfully built outputs (unless an OS-level publish error occurs). Inspect the failure message; do not overwrite source numbers just to pass a test. Compare the source SHA256 in `manifest.json` with the current workbook hash.
4. Restart Streamlit. In Power BI click Refresh. The offline HTML snapshot must be rebuilt separately with `python offline.py` (after successful pipeline). This is an on-demand local refresh, not background monitoring or live Excel calculation.

## 6. Tests and known limitations

Build environment: Python 3.13, NumPy installed. 227 numerical/structural checks passed; 10,000 Monte Carlo prices and H2 FCFF regenerated and compared; database integrity check passed; 10 SQL queries executed. 11 core unit tests passed; the Streamlit UI smoke test was **skipped** because Streamlit could not be installed in the environment. The Windows setup runs the UI smoke test when dependencies are present. DAX and Power BI visual layouts are provided for local verification, not execution-tested. The source workbook was not edited. Financial numbers are based on the corrected Stage 11 data, not fresh market data. Valuation is retrospective, includes analyst assumptions and partial SOTP estimates; the stage 11 PDF documents limitations. No prediction of stock returns, guaranteed deal financing or investment recommendations.

## 7. Portfolio and GitHub

Project layout:

```
FIN360_AI_Stage12/
  README.md                  # this guide
  workbook.py                # Excel reader
  analytics.py               # DCF, IRR, Monte Carlo
  pipeline.py                # ETL and validation
  simulation.py              # Stage 8 engine
  dashboard.py / app.py      # SQL access + Streamlit
  offline.py / run_sql.py    # offline preview / SQL runner
  requirements*.txt         # dependencies
  setup_windows.bat / start_dashboard.bat / refresh_data.bat
  data/source/               # corrected workbook
  data/output/               # prebuilt SQLite, CSV and manifest
  sql/queries.sql
  powerbi/                   # report instructions, DAX and theme
  tests/                     # automated tests
  docs/                      # research PDF, offline preview, data dictionary, test logs
  .github/workflows/tests.yml
  .gitignore
```

Create a **private** GitHub repository first; review source workbook and report for any personal information and third-party data redistribution restrictions before publishing. The `.gitignore` excludes source XLSX, generated data and PBIX by default. The CI workflow compiles source; it runs fixture-dependent tests only if the workbook exists and is explicitly checked in and the database built. To demonstrate publicly, use code and sanitized sample data or publish screenshots if permitted. Do not claim a live feed or trained AI model. After personally running and understanding it, describe the work as a reproducible financial analytics pipeline with validated valuation, risk and deal dashboards.

Official documentation: https://docs.streamlit.io/get-started/installation/command-line ; https://docs.streamlit.io/develop/concepts/app-testing ; https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-quickstart-learn-dax-basics .
