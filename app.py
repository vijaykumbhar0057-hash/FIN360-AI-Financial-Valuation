"""Run: python -m streamlit run app.py. Read-only local research dashboard."""
import streamlit as st
import pandas as pd
import plotly.express as px
from dashboard import query,scenario,valuation,DB
st.set_page_config(page_title='FIN360 AI | Financial Intelligence',layout='wide')
st.title('FIN360 AI | Financial intelligence')
st.caption('Retrospective 30 Sep 2026 • M&M standalone and hypothetical Automotive Axles deals • ₹ crore unless noted')
if not DB.exists():st.error('Database missing. Run python pipeline.py first.');st.stop()
sc=st.sidebar.selectbox('Scenario',['Bear','Base','Bull'],index=1)
page=st.sidebar.radio('Workspace',['Overview','Financial statements','Valuation lab','Monte Carlo risk','M&A advisory','LBO & covenants','Data quality & sources'])
st.sidebar.caption('Analyst assumptions, not a live quote or investment recommendation. Excel recalculation and pipeline refresh are separate.')
q=scenario(sc); money=lambda x:f'₹{x:,.2f}'; pct=lambda x:f'{x:.2%}'
def df(sql,params=()):return pd.DataFrame(query(sql,params))
def table(data):st.dataframe(data,hide_index=True,use_container_width=True)
def chart(data,x,y,kind='line',**kwargs):
    fig=(px.line if kind=='line' else px.bar)(data,x=x,y=y,**kwargs);fig.update_layout(template='plotly_white',legend_title_text='',margin=dict(l=15,r=15,t=30,b=15));st.plotly_chart(fig,use_container_width=True)
def metrics(items):
    for col,(label,value) in zip(st.columns(len(items)),items):col.metric(label,value)
if page=='Overview':
    metrics([('DCF-SOTP / share',money(q['sotp_price'])),('Comparable-SOTP',money(q['comps_price'])),('FY31 PAT (Cr)',money(q['fy31_pat_cr'])),('Corrected LBO IRR',pct(q['irr']))])
    a=df('SELECT scenario,sotp_price,comps_price,reference_price FROM valuation');chart(a,'scenario',['sotp_price','comps_price','reference_price'],'bar',barmode='group',labels={'value':'INR/share'})
    table(df('SELECT * FROM v_scenario_dashboard'))
    st.info('M&A and LBO are separate hypothetical cases. Neither is included in M&M standalone forecasts.')
elif page=='Financial statements':
    a=df("SELECT * FROM financials WHERE scenario IN ('Actual',?) ORDER BY fiscal_year",(sc,));a['net_margin']=a.pat_cr/a.total_income_cr
    metrics([('FY31 revenue (Cr)',money(a.iloc[-1].operating_revenue_cr)),('FY31 PAT (Cr)',money(a.iloc[-1].pat_cr)),('FY31 cash (Cr)',money(a.iloc[-1].cash_cr))]);chart(a,'fiscal_year',['total_income_cr','pat_cr','cfo_cr'],labels={'value':'INR crore'})
    table(a);st.download_button('Export selected financial statements',a.to_csv(index=False),'financials.csv','text/csv');st.caption('Operating revenue/EBITDA/EBIT intentionally blank for FY22–23 due to comparability. FY27 financials are full-year; DCF only includes H2.')
    st.subheader('Historical ratios');table(df('SELECT * FROM historical_ratios ORDER BY fiscal_year,metric'))
elif page=='Valuation lab':
    v=query('SELECT * FROM valuation WHERE scenario=?',(sc,))[0];cols=st.columns(3)
    w=cols[0].slider('WACC (%)',8.,25.,float(v['wacc']*100),.01)/100;g=cols[1].slider('Terminal growth (%)',0.,7.,float(v['growth']*100),.1)/100;r=cols[2].slider('Terminal ROIC (%)',8.,40.,float(v['roic']*100),.1)/100
    try:
        res=valuation(sc,w,g,r);metrics([('Interactive SOTP / share',money(res['value_per_share'])),('Operating EV (Cr)',money(res['operating_ev'])),('Historical reference',money(v['reference_price']))]);table(pd.DataFrame([res]))
    except ValueError as e:st.error(str(e))
    st.caption('Discount rate/growth/ROIC sensitivity only; explicit FCFF and revised SOTP investment bridge fixed. Not a new full forecast.')
    f=df('SELECT * FROM dcf_flows WHERE scenario=? ORDER BY fiscal_year',(sc,));chart(f,'fiscal_year',['fcff_cr','pv_fcff_cr'],'bar',barmode='group');table(f)
    st.subheader('Peer multiples');table(df('SELECT * FROM peers'));st.subheader('Investment stake proxies');table(df('SELECT * FROM listed_stakes'));table(df('SELECT * FROM private_stakes'))
elif page=='Monte Carlo risk':
    r=query('SELECT * FROM risk_summary')[0];metrics([('Runs',f"{r['runs']:,}"),('Median',money(r['median'])),('P5',money(r['p5'])),('P95',money(r['p95']))]);a=df('SELECT value_per_share,h2_fcff_cr,wacc,margin_shock FROM monte_carlo');fig=px.histogram(a,x='value_per_share',nbins=45,labels={'value_per_share':'INR/share'});fig.add_vline(x=r['reference_price'],line_dash='dash',annotation_text='Historical reference');st.plotly_chart(fig,use_container_width=True)
    threshold=st.slider('Reference threshold (₹)',500,6500,int(r['reference_price']),50);st.metric('Conditional fraction at or above threshold',pct((a.value_per_share>=threshold).mean()));st.metric('Negative H2 FCFF fraction',pct(r['fraction_negative_h2']));table(df('SELECT * FROM risk_inputs'));st.caption('Frozen Stage 8 base-case simulation; scenario selector does not change it. Assumed distributions, not predicted trading probabilities.')
    st.download_button('Download 10,000 stored runs',df('SELECT * FROM monte_carlo ORDER BY run_id').to_csv(index=False),'monte_carlo.csv','text/csv')
elif page=='M&A advisory':
    a=df('SELECT * FROM ma_forecast WHERE scenario=? ORDER BY fiscal_year',(sc,));d=query('SELECT * FROM ma_deal WHERE scenario=?',(sc,))[0];metrics([('Purchase consideration (Cr)',money(d['purchase_cr'])),('FY28 EPS impact',pct(d['fy28_eps_impact'])),('FY29 ROIC',pct(d['fy29_roic']))]);a['eps_impact_pct']=a.eps_impact*100;chart(a,'fiscal_year','eps_impact_pct','bar',labels={'eps_impact_pct':'EPS change (%)'});chart(a,'fiscal_year',['standalone_eps','proforma_eps']);table(a);st.caption('Hypothetical strategic deal; not full Mahindra Group consolidation. Positive EPS change does not establish value creation.')
elif page=='LBO & covenants':
    d=query('SELECT * FROM lbo_deal WHERE scenario=?',(sc,))[0];a=df('SELECT * FROM lbo_forecast WHERE scenario=? ORDER BY fiscal_year',(sc,));metrics([('Annualized IRR',pct(d['irr'])),('MOIC',f"{d['moic']:.2f}x"),('Equity cures (Cr)',money(d['cures_cr'])),('Warning periods',f"{d['warning_periods']}/5")]);chart(a,'fiscal_year',['senior_debt_cr','junior_debt_cr','cash_cr']);a['dscr_min']=d['dscr_min'];chart(a,'fiscal_year',['dscr','dscr_min'],labels={'value':'Multiple (x)'});table(a);table(df('SELECT * FROM sponsor_cashflows WHERE scenario=?',(sc,)));st.warning('Liquidity cures do not automatically resolve contractual covenant breaches. Corrected Stage 11 LTM EBITDA is used; financing is hypothetical.')
else:
    m=query('SELECT * FROM metadata')[0];metrics([('Source worksheets',str(m['worksheet_count'])),('Formula cells scanned',f"{m['formula_count']:,}"),('Checks passed',str(m['checks']-m['failures']))]);st.json(m);table(df('SELECT * FROM validation'));st.subheader('Source register');table(df('SELECT * FROM sources'));st.subheader('Forecast cell lineage');table(df('SELECT * FROM lineage'));st.caption('Checks establish selected mathematical consistency, not an audit of every workbook input.')
