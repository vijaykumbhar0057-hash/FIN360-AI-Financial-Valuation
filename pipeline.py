"""Extract, transform, validate and publish SQLite + CSV datasets. No Excel recalculation."""
from pathlib import Path
import argparse,csv,hashlib,json,math,sqlite3,tempfile,datetime,os
from contextlib import closing
import numpy as np
from workbook import Workbook
from analytics import dcf,annual_irr,simulate
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'data/source/FIN360_AI_Stage_11_Research_Master.xlsx'
OUTPUT=ROOT/'data/output'
SCENARIOS=['Bear','Base','Bull']

def build(source=SOURCE,output=OUTPUT):
    source=Path(source);output=Path(output);w=Workbook(source);num=w.num;get=w.get
    tables={}; checks=[]; lineage=[]
    def add(table,**row): tables.setdefault(table,[]).append(row)
    def check(name,actual,expected,tol=1e-6):
        diff=actual-expected;add('validation',check_name=name,actual=float(actual),expected=float(expected),difference=float(diff),tolerance=tol,status='PASS' if math.isfinite(diff) and abs(diff)<=tol else 'FAIL')
    def pull(table,scenario,year,s,c,mapping,**extra):
        row=dict(scenario=scenario,fiscal_year=year,**extra)
        for k,r in mapping.items():
            addr=c+str(r);row[k]=num(s,addr);add('lineage',dataset=table,record_key=f'{scenario}:{year}',field=k,sheet=s,cell=addr)
        add(table,**row);return row
    check('Sheet count',len(w.sheets),83,0);check('Cached formula errors',len(w.errors),0,0);check('Missing formula caches',len(w.missing),0,0)
    add('dim_scenario',scenario='Actual',sort_order=0)
    for i,s in enumerate(SCENARIOS,1):add('dim_scenario',scenario=s,sort_order=i)
    for y in range(2022,2032):add('dim_year',fiscal_year=y,label=f'FY{str(y)[-2:]}',year_end=f'{y}-03-31')
    for y,c in zip(range(2022,2027),'BCDEF'):
        def h(s,r): return num(s,c+str(r))
        a=dict(scenario='Actual',fiscal_year=y,period='Full FY',operating_revenue_cr=get('Advanced Ratios',c+'11'),total_income_cr=h('Income Statement',8),ebitda_cr=get('Advanced Ratios',c+'15'),ebit_cr=get('Advanced Ratios',c+'14'),pat_cr=h('Income Statement',23),cfo_cr=h('Cash Flow',5),cfi_cr=h('Cash Flow',6),cff_cr=h('Cash Flow',7),cash_cr=h('Balance Sheet',19),assets_cr=h('Balance Sheet',26),equity_cr=h('Balance Sheet',29),liabilities_cr=h('Balance Sheet',36)+h('Balance Sheet',46),debt_cr=h('Advanced Ratios',26))
        add('financials',**a);check(f'FY{y} historical PAT',a['pat_cr'],h('Income Statement',24),.02);check(f'FY{y} historical balance',a['assets_cr'],a['equity_cr']+a['liabilities_cr'],.02)
        check(f'FY{y} historical cash',h('Cash Flow',12),a['cash_cr'],.02)
        for r in [9,10,16,17,20,21,22,26,27,30,31,35,36,39,43,45,51,52,53,54,55,56,60,61,62,63]:
            v=get('Advanced Ratios',c+str(r));add('historical_ratios',fiscal_year=y,metric=get('Advanced Ratios','A'+str(r)),value=v,source_cell=f'Advanced Ratios!{c}{r}')
    for sc,sc_col in zip(SCENARIOS,'BCD'):
        s=sc+' Integrated';d=sc+' DCF';ma='MA '+sc;lbo='LBO '+sc
        for y,c,j in zip(range(2027,2032),'DEFGH','BCDEF'):
            a=pull('financials',sc,y,s,c,dict(operating_revenue_cr=5,total_income_cr=8,ebitda_cr=12,ebit_cr=14,pat_cr=21,cfo_cr=98,cfi_cr=99,cff_cr=100,cash_cr=103,assets_cr=124,equity_cr=127,debt_cr=64),period='Full FY',liabilities_cr=num(s,c+'145')-num(s,c+'127'))
            check(f'{sc} FY{y} balance',a['assets_cr'],a['equity_cr']+a['liabilities_cr'],.02)
            check(f'{sc} FY{y} cash',a['cash_cr'],sum(num(s,c+str(r)) for r in (97,98,99,100,101)),.02)
            f=pull('dcf_flows',sc,y,d,j,dict(years=5,revenue_cr=8,ebit_cr=9,nopat_cr=11,da_cr=12,capex_signed_cr=13,lease_signed_cr=14,trade_wc_signed_cr=15,other_wc_signed_cr=16,fcff_cr=17,discount_factor=18,pv_fcff_cr=19),period='H2 only' if y==2027 else 'Full FY')
            check(f'{sc} FY{y} FCFF',f['fcff_cr'],sum(f[k] for k in ('nopat_cr','da_cr','capex_signed_cr','lease_signed_cr','trade_wc_signed_cr','other_wc_signed_cr')))
            check(f'{sc} FY{y} discounted FCFF',f['pv_fcff_cr'],f['fcff_cr']*f['discount_factor'])
            m=pull('ma_forecast',sc,y,ma,j,dict(revenue_cr=67,pat_cr=77,standalone_eps=83,proforma_eps=84,eps_impact=85,cash_cr=97,assets_cr=106,liabilities_cr=116,equity_liabilities_cr=117,roic=127,economic_profit_cr=129,cash_shortfall_cr=137),period='Full FY; H2 target in FY27')
            check(f'{sc} FY{y} M&A EPS',m['eps_impact'],m['proforma_eps']/m['standalone_eps']-1);check(f'{sc} FY{y} M&A balance',m['assets_cr'],m['equity_liabilities_cr'],.02)
            l=pull('lbo_forecast',sc,y,lbo,j,dict(revenue_cr=8,ebitda_cr=9,ltm_ebitda_cr=74,pat_cr=28,cfo_cr=45,cfi_cr=46,cff_cr=59,cash_cr=60,debt_cr=58,senior_debt_cr=56,junior_debt_cr=57,interest_cr=23,cure_cr=51,assets_cr=67,equity_cr=68,liabilities_cr=69,leverage=75,cfads_cr=77,debt_service_cr=78,dscr=79,exit_proceeds_cr=93,moic=95),period='H2 only' if y==2027 else 'Full FY',covenant_status=get(lbo,j+'82'))
            check(f'{sc} FY{y} LBO balance',l['assets_cr'],l['equity_cr']+l['liabilities_cr'],.02);check(f'{sc} FY{y} LBO DSCR',l['dscr'],l['cfads_cr']/l['debt_service_cr']);check(f'{sc} FY{y} LBO cash',l['cash_cr'],num(lbo,j+'30')+l['cfo_cr']+l['cfi_cr']+l['cff_cr'],.02)
        p=lambda sheet,row:num(sheet,sc_col+str(row))
        v=dict(scenario=sc,reference_price=p('SOTP Summary',26),shares_cr=p('SOTP Inputs',12),wacc=p('DCF Inputs',5),tax=p('DCF Inputs',7),growth=p('DCF Inputs',8),roic=p('DCF Inputs',9),terminal_nopat_cr=num(d,'B26'),operating_ev_cr=p('SOTP Summary',5),net_bridge_cr=p('SOTP Summary',23),listed_cr=p('SOTP Summary',17),private_cr=p('SOTP Summary',21),residual_cr=p('SOTP Summary',14),other_net_cr=sum(p('SOTP Summary',r) for r in range(6,10)),dcf_price=p('SOTP Summary',28),sotp_price=p('SOTP Summary',25),comps_price=p('SOTP Summary',35),probability=p('Risk Dashboard',6))
        add('valuation',**v);fs=[r for r in tables['dcf_flows'] if r['scenario']==sc];res=dcf([r['fcff_cr'] for r in fs],[r['years'] for r in fs],v['terminal_nopat_cr'],v['wacc'],v['growth'],v['roic'],v['net_bridge_cr'],v['shares_cr']);check(sc+' DCF operating EV',res['operating_ev'],v['operating_ev_cr']);check(sc+' SOTP price',res['value_per_share'],v['sotp_price']);check(sc+' investment bridge',v['net_bridge_cr'],sum(v[k] for k in ('listed_cr','private_cr','residual_cr','other_net_cr')))
        add('ma_deal',scenario=sc,purchase_cr=p('MA Summary',6),goodwill_cr=p('MA Summary',13),debt_cr=p('MA Summary',11),fy28_eps_impact=p('MA Summary',17),fy29_roic=p('MA Summary',21),fy29_economic_profit_cr=p('MA Summary',22),max_cash_shortfall_cr=p('MA Summary',32))
        q=dict(scenario=sc,purchase_cr=p('LBO Summary',5),entry_ebitda_cr=num('LBO Actuals','B13'),entry_multiple=p('LBO Summary',7),initial_equity_cr=p('LBO Summary',10),cures_cr=p('LBO Summary',25),capital_cr=p('LBO Summary',26),exit_proceeds_cr=p('LBO Summary',24),irr=p('LBO Summary',28),moic=p('LBO Summary',27),hurdle=p('LBO Summary',29),dscr_min=p('LBO Inputs',19),warning_periods=int(p('LBO Summary',31)),entry_leverage=p('LBO Summary',11),exit_multiple=p('LBO Summary',20),exit_debt_cr=p('LBO Summary',19));add('lbo_deal',**q)
        cfs=[num('LBO Returns',c+str(6+SCENARIOS.index(sc))) for c in 'BCDEFGHIJK'];check(sc+' IRR',annual_irr(cfs),q['irr']);check(sc+' MOIC',q['exit_proceeds_cr']/q['capital_cr'],q['moic']);check(sc+' capital',q['initial_equity_cr']+q['cures_cr'],q['capital_cr']);check(sc+' entry sources and uses',p('LBO Entry',22),0)
        for i,cf in enumerate(cfs):add('sponsor_cashflows',scenario=sc,elapsed_years=i/2,cashflow_cr=cf)
    for r in range(5,14):
        s='Listed Stakes';add('listed_stakes',company=get(s,f'A{r}'),shares=num(s,f'B{r}'),ownership=num(s,f'C{r}'),share_price=num(s,f'D{r}'),gross_value_cr=num(s,f'E{r}'),book_proxy_cr=num(s,f'F{r}'),source=get(s,f'H{r}'));check(f'Listed stake {r}',num(s,f'B{r}')*num(s,f'D{r}')/1e7,num(s,f'E{r}'))
    for r in (5,6):
        s='Private Stakes';add('private_stakes',company=get(s,f'A{r}'),reference_equity_cr=num(s,f'D{r}'),ownership_proxy=num(s,f'E{r}'),gross_stake_cr=num(s,f'D{r}')*num(s,f'E{r}'),book_proxy_cr=num(s,f'F{r}'))
    for c in 'BCD':
        s='Peer Multiples';add('peers',company=get(s,c+'4'),price=num(s,c+'5'),market_cap_cr=num(s,c+'7'),pe=num(s,c+'19'),pb=num(s,c+'20'),ev_ebitda=num(s,c+'23'),ev_ebit=num(s,c+'24'),forward_pe=num(s,c+'30'),forward_ev_ebitda=num(s,c+'33'),forward_ev_ebit=num(s,c+'34'))
    for r in range(5,14):add('sources',source_id=get('Research Sources',f'A{r}'),source=get('Research Sources',f'B{r}'),evidence=get('Research Sources',f'C{r}'),url=get('Research Sources',f'D{r}'))
    for r in range(5,16):add('risk_inputs',driver=get('Risk Inputs',f'A{r}'),mean=num('Risk Inputs',f'B{r}'),stddev=num('Risk Inputs',f'C{r}'),minimum=num('Risk Inputs',f'D{r}'),maximum=num('Risk Inputs',f'E{r}'),factor_loading=num('Risk Inputs',f'F{r}'))
    for r in range(5,10005):
        vals=[num('Monte Carlo Runs',c+str(r)) for c in 'ABCDEFGHIJKLMNOPQ'];keys=['run_id','growth_shock','margin_shock','capex_factor','wacc','terminal_growth','terminal_roic','listed_factor','listed_discount','private_factor','private_discount','receivable_days','h2_fcff_cr','pv_explicit_cr','pv_terminal_cr','net_bridge_cr','value_per_share'];row=dict(zip(keys,vals));row['run_id']=int(row['run_id']);add('monte_carlo',**row)
    prices=np.array([r['value_per_share'] for r in tables['monte_carlo']]);ref=num('WACC Model','B6');stats=dict(runs=len(prices),mean=float(prices.mean()),median=float(np.median(prices)),sd=float(prices.std(ddof=1)),p5=float(np.percentile(prices,5)),p25=float(np.percentile(prices,25)),p75=float(np.percentile(prices,75)),p95=float(np.percentile(prices,95)),fraction_ge_reference=float(np.mean(prices>=ref)),fraction_negative_h2=float(np.mean([r['h2_fcff_cr']<0 for r in tables['monte_carlo']])),reference_price=ref)
    add('risk_summary',**stats)
    for k,r in [('runs',10),('mean',11),('sd',12),('p5',13),('p25',14),('median',15),('p75',16),('p95',17),('fraction_ge_reference',20),('fraction_negative_h2',21)]:check('Monte Carlo '+k,stats[k],num('Risk Dashboard','B'+str(r)))
    x,regen,fc,pv,tv,br=simulate(w);check('Monte Carlo regenerated max absolute price difference',float(np.max(np.abs(regen-prices))),0,1e-6)
    check('Monte Carlo regenerated max absolute FCFF difference',float(np.max(np.abs(fc[:,0]-np.array([r['h2_fcff_cr'] for r in tables['monte_carlo']])))),0,1e-6)
    check('Scenario probability sum',sum(r['probability'] for r in tables['valuation']),1);check('Weighted SOTP',sum(r['probability']*r['sotp_price'] for r in tables['valuation']),num('Risk Dashboard','E5'))
    stock=[num('Market History','B'+str(r)) for r in range(5,66)];market=[num('Market History','C'+str(r)) for r in range(5,66)];sr=np.diff(stock)/stock[:-1];mr=np.diff(market)/market[:-1];beta=float(np.cov(sr,mr,ddof=1)[0,1]/np.var(mr,ddof=1));check('Regression beta',beta,num('WACC Model','B26'))
    for i in range(61):add('market_history',observation=i+1,stock_price=stock[i],index_value=market[i],stock_return=None if i==0 else float(sr[i-1]),market_return=None if i==0 else float(mr[i-1]))
    wm=lambda r:num('WACC Model','B'+str(r));ke=wm(18)+beta*wm(19);wacc=wm(15)*ke+wm(16)*wm(23)*(1-wm(22));check('CAPM WACC',wacc,wm(32));add('capital_cost',beta=beta,risk_free=wm(18),erp=wm(19),cost_equity=ke,regression_wacc=wacc,industry_wacc=wm(36),reference_price=ref)
    check('Corrected LTM EBITDA',num('LBO Actuals','B13'),num('LBO Actuals','B5')+num('LBO Actuals','B6')-num('LBO Actuals','B12'));check('Stage 11 reverse DCF reconstructed price',num('Research Bridge','B13'),ref)
    for r in range(5,31):check(f'Stage 11 inherited control {r}',num('Stage 11 Checks',f'B{r}'),0,.02)
    failures=[r for r in tables['validation'] if r['status']=='FAIL'];
    if failures: raise RuntimeError('Validation failures: '+json.dumps(failures,indent=2))
    metadata=dict(source_file=source.name,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),reference_date='2026-09-30',generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),worksheet_count=len(w.sheets),formula_count=w.formulas,checks=len(tables['validation']),failures=len(failures),scope='Cached workbook snapshot; recalculated selected metrics, not all Excel formulas')
    add('metadata',**metadata)
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        p=Path(tmp);db=p/'fin360.sqlite'
        with closing(sqlite3.connect(db)) as con:
            for name,rows in tables.items():
                cols=list(rows[0]); assert all(set(r)==set(cols) for r in rows),name
                types=['REAL' if any(isinstance(r[k],float) for r in rows) else 'INTEGER' if any(isinstance(r[k],int) for r in rows) else 'TEXT' for k in cols]
                con.execute(f'CREATE TABLE {name} ('+', '.join(f'"{k}" {t}' for k,t in zip(cols,types))+')')
                con.executemany(f'INSERT INTO {name} VALUES ('+','.join('?' for _ in cols)+')',([r[k] for k in cols] for r in rows))
                with (p/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as out:wr=csv.DictWriter(out,fieldnames=cols);wr.writeheader();wr.writerows(rows)
            for t in ('financials','dcf_flows','ma_forecast','lbo_forecast'):con.execute(f'CREATE UNIQUE INDEX ix_{t} ON {t}(scenario,fiscal_year)')
            for t in ('valuation','ma_deal','lbo_deal','dim_scenario'):con.execute(f'CREATE UNIQUE INDEX ix_{t} ON {t}(scenario)')
            con.execute('CREATE UNIQUE INDEX ix_runs ON monte_carlo(run_id)');con.execute('CREATE UNIQUE INDEX ix_year ON dim_year(fiscal_year)')
            con.execute('CREATE VIEW v_scenario_dashboard AS SELECT v.scenario, f.operating_revenue_cr AS fy31_revenue_cr,f.pat_cr AS fy31_pat_cr,v.sotp_price,v.comps_price,m.fy28_eps_impact,m.fy29_roic,l.irr,l.moic,l.cures_cr,l.warning_periods FROM valuation v JOIN financials f ON f.scenario=v.scenario AND f.fiscal_year=2031 JOIN ma_deal m USING(scenario) JOIN lbo_deal l USING(scenario)')
            con.commit()
            assert con.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        metadata['table_rows']={k:len(v) for k,v in tables.items()};(p/'manifest.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
        for f in p.iterdir():os.replace(f,output/f.name)
    print(json.dumps(metadata,indent=2));return metadata

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,default=SOURCE);parser.add_argument('--output',type=Path,default=OUTPUT);a=parser.parse_args();build(a.source,a.output)
