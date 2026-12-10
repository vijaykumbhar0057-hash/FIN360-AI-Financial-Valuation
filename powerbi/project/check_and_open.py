import argparse,csv,json,math,os,sys,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path(r'C:\FIN360_AI\FIN360_AI_Stage12\data\output'));p.add_argument('--check-only',action='store_true');a=p.parse_args()
try:
    schema=json.loads((ROOT/'expected_schema.json').read_text(encoding='utf-8')); rows={}
    for t,cols in schema.items():
        with (a.source/(t+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if not set(cols)<=set(reader.fieldnames or []):raise ValueError('Missing columns in '+t)
            rows[t]=list(reader)
        if not rows[t]:raise ValueError('Empty table '+t)
        for r in rows[t]:
            for c,ty in cols.items():
                if ty in ('int64','double') and r[c]!='':
                    v=float(r[c]);assert math.isfinite(v) and (ty!='int64' or v.is_integer()),(t,c,r[c])
        print('OK',t,len(rows[t]),'rows')
    for d,k,ts in [('dim_scenario','scenario',['financials','valuation','dcf_flows','ma_deal','ma_forecast','lbo_deal','lbo_forecast','sponsor_cashflows']),('dim_year','fiscal_year',['financials','dcf_flows','ma_forecast','lbo_forecast','historical_ratios'])]:
        keys=[r[k] for r in rows[d]];assert len(set(keys))==len(keys) and all(keys),d
        for t in ts:assert {r[k] for r in rows[t]}<=set(keys),t
    for t,keys in [('financials',['scenario','fiscal_year']),('valuation',['scenario']),('dcf_flows',['scenario','fiscal_year']),('ma_deal',['scenario']),('ma_forecast',['scenario','fiscal_year']),('lbo_deal',['scenario']),('lbo_forecast',['scenario','fiscal_year']),('monte_carlo',['run_id'])]:
        assert len({tuple(r[k] for k in keys) for r in rows[t]})==len(rows[t]),'Duplicate grain '+t
    assert all(r['status']=='PASS' for r in rows['validation']),'Source validation failure'
    assert math.isclose(sum(float(r['probability']) for r in rows['valuation']),1,abs_tol=1e-8)
    assert len(rows['monte_carlo'])==int(rows['risk_summary'][0]['runs'])
    vals=[float(r['value_per_share']) for r in rows['monte_carlo']]
    assert math.isclose(statistics.median(vals),float(rows['risk_summary'][0]['median']),abs_tol=1e-6)
    print('PASS: types, keys, source validation, probability weights, MC count and median.')
    print('Weighted valuation:',round(sum(float(r['probability'])*float(r['sotp_price']) for r in rows['valuation']),2))
    if not a.check_only:
        if os.name=='nt':
            if a.source.resolve()!=Path(r'C:\FIN360_AI\FIN360_AI_Stage12\data\output').resolve():raise ValueError('Report uses default path. See README to relocate data.')
            os.startfile(str(ROOT/'FIN360_Module1_Valuation.pbip'))
        else:print('Open the PBIP in Power BI Desktop on Windows.')
except Exception as e:
    print('PRE-FLIGHT FAILED:',repr(e));sys.exit(1)
