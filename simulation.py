"""FIN360 AI Stage 8 | Python 3 + NumPy. Run with Stage 7 XLSX in same folder.
Usage: python FIN360_AI_Stage_8_Simulation.py [stage7.xlsx]
Outputs stage8_simulations.csv and prints summary. All market/financial inputs are
cached values from Stage 7; recalculate/save Stage 7 in Excel before rerunning if edited.
This is a valuation overlay, not a new three-statement forecast.
"""
import sys, csv, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

N=10000
SEED=3602026
DRIVERS=["Annual revenue growth shock","EBIT margin shock","Cash capex factor","WACC","Terminal growth","Terminal ROIC","Listed value factor","Listed discount","Private value factor","Private discount","Extra receivable days"]
# central, standard deviation, lower bound, upper bound, common factor loading
SPECS=np.array([[0,.025,-.075,.075,.65],[0,.015,-.045,.045,.65],[1,.12,.7,1.4,.25],
 [.1522000531836862,.015,.11,.20,-.55],[.04,.008,.02,.06,.35],[.20,.035,.10,.32,.35],
 [1,.18,.55,1.55,.65],[.20,.07,.05,.45,-.5],[1,.30,.35,1.9,.6],[.25,.08,.05,.50,-.45],
 [0,4,-10,15,-.5]])
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def load(path):
    with zipfile.ZipFile(path) as z:
        root=ET.fromstring(z.read('xl/workbook.xml'))
        rel=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        targets={x.get('Id'):x.get('Target') for x in rel}
        names={s.get('name'):targets[s.get('{'+NS['r']+'}id')] for s in root.find('m:sheets',NS)}
        def sheet(name):
            t=names[name]; t=t.lstrip('/') if t.startswith('/') else 'xl/'+t
            rt=ET.fromstring(z.read(t))
            return {c.get('r'):float(c.find('m:v',NS).text) for c in rt.findall('.//m:c',NS)
                    if c.find('m:v',NS) is not None and c.get('t','n')=='n' and c.find('m:v',NS).text is not None}
        d=sheet('Base DCF'); i=sheet('Base Integrated'); s=sheet('SOTP Summary'); inp=sheet('DCF Inputs')
        get=lambda row: np.array([d[f'{k}{row}'] for k in 'BCDEF'])
        wc=lambda k: i[k+'37']+i[k+'39']+i[k+'40']-sum(i[k+str(r)] for r in range(41,45))
        return dict(t=get(5),rev=get(8),ebit=get(9),da=get(12),capex=-get(13),lease=-get(14),
             wc=np.array([wc(k) for k in 'DEFGH']),opening_wc=wc('C'),h1=i['C5'],tax=inp['C7'],
             listed=s['C15'],private=s['C18']+s['C19'],residual=s['C13'],
             other=sum(s['C'+str(r)] for r in range(6,10)),shares=inp['C14'],reference=inp['C15'],
             wacc=inp['C5'],growth=inp['C8'],roic=inp['C9'],base=s['C25'],
             scenarios=np.array([s[k+'25'] for k in 'BCD']))
def specs_for(b):
    a=SPECS.copy()
    a[3,0]=b['wacc'];a[4,0]=b['growth'];a[5,0]=b['roic']
    return a
def evaluate(x,b,details=False):
    x=np.atleast_2d(x)
    growth,margin,cap,w,g,roic,lf,ld,pf,pd,days=x.T
    scale=(1+growth[:,None])**b['t']
    rev=b['rev']*scale
    ebit=(b['ebit']/b['rev']+margin[:,None])*rev
    nopat=ebit*(1-b['tax'])
    annual=rev.copy();annual[:,0]+=b['h1']
    wc=b['wc']*scale+annual*days[:,None]/365
    delta=wc-np.column_stack([np.full(len(x),b['opening_wc']),wc[:,:-1]])
    fcff=nopat+b['da']*scale-b['capex']*scale*cap[:,None]-b['lease']-delta
    terminal=nopat[:,-1]*(1+g)*(1-g/roic)
    if np.any(w<=g) or np.any(roic<=g): raise ValueError("Invalid terminal assumptions")
    df=(1+w[:,None])**(-b['t'])
    pv=(fcff*df).sum(axis=1); tv=terminal/(w-g)*df[:,-1]
    bridge=b['other']+b['residual']+b['listed']*lf*(1-ld)+b['private']*pf*(1-pd)
    price=(pv+tv+bridge)/b['shares']
    return (price,fcff,pv,tv,bridge) if details else price
def simulate(b):
    a=specs_for(b); rng=np.random.default_rng(SEED)
    loadings=a[:,4]
    z=rng.standard_normal((N,1))*loadings+rng.standard_normal((N,len(a)))*np.sqrt(1-loadings**2)
    raw=a[:,0]+z*a[:,1]; x=np.clip(raw,a[:,2],a[:,3])
    p,fcff,pv,tv,bridge=evaluate(x,b,True)
    return x,p,fcff,pv,tv,bridge,raw
if __name__=='__main__':
    f=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('FIN360_AI_Stage_7_Comparable_SOTP_Valuation.xlsx')
    b=load(f); x,p,fcff,pv,tv,bridge,raw=simulate(b)
    assert abs(evaluate(specs_for(b)[:,0],b)[0]-b['base'])<1e-6
    assert len(p)==N and np.isfinite(p).all()
    print('Mean, SD:', p.mean(),p.std(ddof=1))
    print('P5/P25/P50/P75/P95:',np.percentile(p,[5,25,50,75,95]))
    print('Fraction >= historical reference:',np.mean(p>=b['reference']))
    out=Path(__file__).with_name('stage8_simulations.csv')
    with out.open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['Run']+DRIVERS+['H2 FCFF','PV explicit','PV terminal','Equity bridge','Value per share'])
        wr.writerows(np.column_stack([np.arange(1,N+1),x,fcff[:,0],pv,tv,bridge,p]))
    print('Saved',out)
