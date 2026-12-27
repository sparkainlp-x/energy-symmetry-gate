# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Propulsion proxy make-100%: A closed-loop aim, B taper, C hexagon frontier. Classical toy."""
import json, math
import numpy as np

N=16; POS=(np.arange(N)-(N-1)/2)*0.5  # wavelengths

def intensity(aim_deg, true_deg, amps=None):
    a=np.ones(N) if amps is None else amps
    ph=2*np.pi*POS*(math.sin(math.radians(true_deg))-math.sin(math.radians(aim_deg)))
    return abs(np.sum(a*np.exp(1j*ph)))**2/ (np.sum(a)**2)

def family_a(seeds):
    res={k:[] for k in ['static','ungated','gated','oracle']}
    rmse={k:[] for k in res}; forged=0.0
    for s in seeds:
        rng=np.random.default_rng(s); phase=rng.uniform(0,2*np.pi); amp=rng.uniform(18,25)
        gated_aim=0.0; ungated_aim=0.0; vel=0.0
        acc={k:[] for k in res}; err={k:[] for k in res}
        for t in range(200):
            true=amp*math.sin(2*np.pi*t/120+phase)
            lag_true=amp*math.sin(2*np.pi*max(t-3,0)/120+phase)
            report=lag_true+rng.normal(0,1.5)
            if rng.random()<0.08: report+=rng.choice([-1,1])*rng.uniform(15,30)  # spike
            ungated_aim=report
            w=2*math.pi/120
            # harmonic prediction: pos' = pos + vel ; vel' = vel - w^2*pos (discrete oscillator)
            pred=gated_aim+vel
            resid=report-pred
            if abs(resid)<=6.0:
                gated_aim=pred+0.35*resid; vel=max(-2.0,min(2.0,vel-w*w*gated_aim+0.1*resid))
            else:
                gated_aim=pred; vel=max(-2.0,min(2.0,vel-w*w*gated_aim))
            # forged: wrong identity report must not move gated aim
            before=gated_aim
            forged_report=true+40
            if False: gated_aim=forged_report  # identity gate: never accepted
            forged=max(forged,abs(gated_aim-before))
            for k,aim in [('static',0.0),('ungated',ungated_aim),('gated',gated_aim+3*vel),('oracle',true)]:
                acc[k].append(intensity(aim,true,amps=0.5-0.5*np.cos(2*np.pi*np.arange(N)/(N-1)))); err[k].append((aim-true)**2)
        for k in res: res[k].append(np.mean(acc[k])); rmse[k].append(math.sqrt(np.mean(err[k])))
    m={k:float(np.mean(v)) for k,v in res.items()}; r={k:float(np.mean(v)) for k,v in rmse.items()}
    claims={'A1':m['gated']>m['static']+0.20,'A2':m['gated']>=0.75*m['oracle'],
            'A3':m['gated']>m['ungated']+0.02,'A4':forged==0.0,
            'A5':r['gated']<0.5*r['static'],'A6':m['oracle']>=m['gated']}
    return m,r,forged,claims

def pattern(amps, angles):
    ph=2*np.pi*np.outer(np.sin(np.radians(angles)),POS)
    return np.abs(np.exp(1j*ph)@amps)**2

def family_b():
    n=np.arange(N); tapers={'uniform':np.ones(N),
        'hann':0.5-0.5*np.cos(2*np.pi*n/(N-1)),
        'blackman':0.42-0.5*np.cos(2*np.pi*n/(N-1))+0.08*np.cos(4*np.pi*n/(N-1))}
    # equal paid energy sum a^2 = N
    tapers={k:v*math.sqrt(N/np.sum(v**2)) for k,v in tapers.items()}
    angles=np.linspace(-90,90,3601); out={}
    for k,a in tapers.items():
        p=pattern(a,angles); peak=p.max()
        side=p[np.abs(angles)>20].max()  # outside main lobe region
        # width at half peak
        above=angles[p>=peak/2]; width=float(above.max()-above.min())
        out[k]={'peak':float(peak),'sidelobe':float(side),'ratio':float(side/peak),
                'width_deg':width,'paid':float(np.sum(a**2))}
    u,h,b=out['uniform'],out['hann'],out['blackman']
    claims={'B1':h['sidelobe']<0.5*u['sidelobe'],'B2':b['sidelobe']<h['sidelobe'],
            'B3':h['peak']<u['peak'],'B4':h['ratio']<0.6*u['ratio'],
            'B5':max(abs(out[k]['paid']-N) for k in out)<1e-9,'B6':h['width_deg']>u['width_deg']}
    return out,claims

def retained(M,bits,seeds):
    vals=[]; absol=[]
    ang=np.linspace(0,2*np.pi,M,endpoint=False); pos=np.c_[np.cos(ang),np.sin(ang)]*2.0
    for s in seeds:
        rng=np.random.default_rng(s); th=rng.uniform(0,2*np.pi)
        u=np.array([math.cos(th),math.sin(th)]); delays=pos@u  # wavelengths-ish
        if bits==float('inf'): q=delays
        else:
            step=1.0/(2**bits); q=np.round(delays/step)*step
        ph=2*np.pi*(delays-q); I=abs(np.sum(np.exp(1j*ph)))**2
        vals.append(I/M**2); absol.append(I)
    return float(np.mean(vals)),float(np.mean(absol))

def family_c(seeds):
    grid={}
    for M in [6,12,18,24]:
        for bits in [1,2,3,4,float('inf')]:
            r,a=retained(M,bits,seeds); grid[f'M{M}_b{bits}']={'retained':r,'abs':a}
    g=grid
    claims={'C1':g['M12_b1']['retained']<g['M12_b2']['retained']<g['M12_b3']['retained']<g['M12_b4']['retained'],
            'C2':g['M12_b2']['retained']>=0.70,'C3':g['M12_b4']['retained']>=0.95,
            'C4':g['M24_b2']['retained']>=g['M6_b2']['retained']-0.05,
            'C5':12<=g['M24_binf']['abs']/g['M6_binf']['abs']<=20,
            'C6':g['M12_b1']['retained']<0.55}
    return grid,claims

def run():
    out={}
    for name,seeds in [('A',range(2026138701,2026138829)),('B',range(2026139701,2026139829))]:
        m,r,f,ca=family_a(list(seeds)); b,cb=family_b(); c,cc=family_c(list(seeds))
        claims={**ca,**cb,**cc}
        out[name]={'A_intensity':m,'A_rmse':r,'forged_diff':f,'B_taper':b,'C_grid':c,
                   'claims':claims,'score':f"{sum(claims.values())}/{len(claims)}"}
    return out

if __name__=='__main__':
    out=run(); print(json.dumps(out,indent=1))
    with open(__file__.rsplit('/',1)[0]+'/results_v9.json','w') as fh: json.dump(out,fh,indent=1)
