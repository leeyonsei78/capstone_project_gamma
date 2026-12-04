import itertools, math, random, csv, json, statistics
from pathlib import Path
from functools import lru_cache
@lru_cache(None)
def mi(es):
    total=0.
    for obs in itertools.product((0,1),repeat=len(es)):
        p=[.5*math.prod(1-e if o==s else e for o,e in zip(obs,es)) for s in (0,1)]
        for x in p:
            if x: total+=x*math.log2(x/(.5*sum(p)))
    return total

def solve(es,cost,budget,mandatory,horizon,reserve):
    n=len(es); chosen=[]; left=budget
    for t in range(n):
        end=min(n,t+horizon); candidates=[]
        for a in itertools.product((0,1),repeat=end-t):
            spend=sum(cost[j]*a[j-t] for j in range(t,end))
            if spend>left or any(mandatory[j] and not a[j-t] for j in range(t,end)): continue
            if reserve and spend+sum(cost[j] for j in range(end,n) if mandatory[j])>left: continue
            risk=mi(tuple(.5 if b else e for e,b in zip(es[:end],chosen+list(a))))
            candidates.append((risk,spend,a))
        if not candidates:return None
        a=min(candidates)[2][0];chosen.append(a);left-=cost[t]*a
    return mi(tuple(.5 if b else e for e,b in zip(es,chosen)))

def run():
    rows=[]
    for seed in range(300):
        rng=random.Random(seed); n=5; es=tuple(round(rng.uniform(.02,.45),3) for _ in range(n)); cost=[rng.randint(1,3) for _ in es]; mandatory=[False]*4+[True]; budget=cost[-1]+rng.randint(1,4)
        opt=solve(es,cost,budget,mandatory,n,True)
        assert opt is not None
        for name,h,r in [('greedy',1,False),('mpc3',3,False),('reserve_greedy',1,True),('scrp3',3,True),('exact',5,True)]:
            v=solve(es,cost,budget,mandatory,h,r)
            if v is not None: assert v>=opt-1e-10
            if r: assert v is not None
            rows.append(dict(seed=seed,errors=str(es),cost=str(cost),budget=budget,policy=name,feasible=v is not None,leakage=v,gap=None if v is None else v-opt))
    out=Path(__file__).parent
    with (out/'results.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    summary={}
    for name in dict.fromkeys(r['policy'] for r in rows):
        rr=[r for r in rows if r['policy']==name]; ok=[r for r in rr if r['feasible']]; gaps=[r['gap'] for r in ok]; summary[name]=dict(n=len(rr),feasible=len(ok),mean_gap=statistics.mean(gaps),max_gap=max(gaps),optimal=sum(g<1e-10 for g in gaps))
    (out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':run()
