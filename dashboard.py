"""Read-only dashboard data access; shared by Streamlit and tests."""
from pathlib import Path
import sqlite3
from contextlib import closing
from analytics import dcf
DB=Path(__file__).resolve().parent/'data/output/fin360.sqlite'

def query(sql,params=(),db=DB):
    path=Path(db).resolve()
    if not path.exists(): raise FileNotFoundError('Run python pipeline.py first')
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as con:
        con.row_factory=sqlite3.Row
        return [dict(r) for r in con.execute(sql,params)]

def scenario(s,db=DB):
    if s not in ('Bear','Base','Bull'):raise ValueError('Unknown scenario')
    return query('SELECT * FROM v_scenario_dashboard WHERE scenario=?',(s,),db)[0]

def valuation(s,wacc=None,growth=None,roic=None,db=DB):
    v=query('SELECT * FROM valuation WHERE scenario=?',(s,),db)[0]
    f=query('SELECT * FROM dcf_flows WHERE scenario=? ORDER BY fiscal_year',(s,),db)
    return dcf([r['fcff_cr'] for r in f],[r['years'] for r in f],v['terminal_nopat_cr'],v['wacc'] if wacc is None else wacc,v['growth'] if growth is None else growth,v['roic'] if roic is None else roic,v['net_bridge_cr'],v['shares_cr'])
