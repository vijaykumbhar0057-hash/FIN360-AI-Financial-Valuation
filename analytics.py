"""Independent financial calculations. Rates are decimal fractions; money is INR crore."""
import math
import numpy as np

def dcf(fcff, years, nopat, wacc, growth, roic, bridge, shares):
    if not (wacc > growth >= 0 and roic > growth and shares > 0):
        raise ValueError('Require WACC > growth >= 0, ROIC > growth, positive shares')
    pv = sum(f/(1+wacc)**t for f,t in zip(fcff,years))
    terminal_fcff = nopat*(1+growth)*(1-growth/roic)
    terminal_pv = terminal_fcff/(wacc-growth)/(1+wacc)**years[-1]
    return dict(pv_explicit=pv,pv_terminal=terminal_pv,operating_ev=pv+terminal_pv,equity_value=pv+terminal_pv+bridge,value_per_share=(pv+terminal_pv+bridge)/shares)

def annual_irr(cashflows):
    """Semiannual timed flows, with one sign change, annualized; bisection."""
    if cashflows[0]>=0 or cashflows[-1]<=0 or any(x>0 for x in cashflows[:-1]):
        raise ValueError('Expected nonpositive interim flows and positive final proceeds')
    def f(r): return sum(x/(1+r)**(i/2) for i,x in enumerate(cashflows))
    lo,hi=-.999,1.
    while f(hi)>0 and hi<100: hi=hi*2+1
    if f(lo)*f(hi)>0: raise ValueError('IRR root not bracketed')
    for _ in range(100):
        mid=(lo+hi)/2
        if f(mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2

def simulate(w):
    """Regenerate Stage 8 using workbook assumptions and fixed random seed."""
    from simulation import evaluate,load
    b=load(w.path); a=np.array([[w.num('Risk Inputs',c+str(r)) for c in 'BCDEF'] for r in range(5,16)])
    n=int(w.num('Risk Inputs','B18')); seed=int(w.num('Risk Inputs','B19'))
    rng=np.random.default_rng(seed); l=a[:,4]
    if np.any(np.abs(l)>1) or np.any(a[:,1]<0) or np.any(a[:,2]>a[:,3]): raise ValueError('Invalid risk parameters')
    z=rng.standard_normal((n,1))*l+rng.standard_normal((n,len(l)))*np.sqrt(1-l*l)
    x=np.clip(a[:,0]+z*a[:,1],a[:,2],a[:,3]); p,fc,pv,tv,br=evaluate(x,b,True)
    return x,p,fc,pv,tv,br
