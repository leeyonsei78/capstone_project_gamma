from math import log2
from itertools import product

def mi(errors):
    total=0.
    for obs in product((0,1),repeat=len(errors)):
        p=[.5,.5]
        for s in (0,1):
            for o,e in zip(obs,errors):
                p[s]*=(1-e if o==s else e)
        for x in p:
            if x: total+=x*log2(x/(.5*sum(p)))
    return total

policies={'protect_early':(.5,.05),'protect_late':(.25,.5),'no_protection':(.25,.05)}
if __name__=='__main__':
    for name,errors in policies.items(): print(name,round(mi(errors),9))
    assert mi(policies['protect_late']) < mi(policies['protect_early'])
    assert abs(mi((.5,.5)))<1e-12
    assert abs(mi((0.,))-1)<1e-12
