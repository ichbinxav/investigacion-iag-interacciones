"""Small common policy layer. Prices must share one currency."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Policy:
    name:str
    calls:float
    tokens:float
    seconds:float
    extra:float
    risk:float|None
    def cost(self,call,per_million,cpu):
        return self.calls*call+self.tokens*per_million/1e6+self.seconds*cpu+self.extra
def choose(plans,call,per_million,cpu,risk_limit=0):
    return min(((p.cost(call,per_million,cpu),p.name) for p in plans
        if p.risk is not None and p.risk<=risk_limit),default=None)
def partition_bounds(sizes,responses,trusted,remaining_faults):
    from federation import bounds
    assert remaining_faults>=0 and not set(responses)&set(trusted)
    assert all(0<=i<len(sizes) and 0<=z<=sizes[i] for i,z in {**responses,**trusted}.items())
    return bounds(sizes,responses,trusted,remaining_faults)
def sensing(A,y):
    from adaptive import route
    assert A.shape==(100,256) and len(y)==100 and ((A==0)|(A==1)).all()
    return route(A,y)
