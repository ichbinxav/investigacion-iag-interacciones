import unittest
from experiment import domains, make_tasks, Agent, program_map
class TestProtocol(unittest.TestCase):
    def test_worlds(self):
        for ops in domains().values():
            tasks=make_tasks(ops,3123)
            self.assertEqual(len(tasks),64)
            self.assertEqual(len({t[2] for t in tasks[:56]}),56)
            for phase,seq,target,ob,va in tasks:
                self.assertEqual(program_map(seq,ops),target)
                self.assertFalse(set(ob)&set(va))
                self.assertGreater(len(target)-len(ob)-len(va),0)
    def test_primitive(self):
        for ops in domains().values():
            t=ops[0];a=Agent(ops,'cold',1,20)
            seq,pred,cost,_,_=a.solve([(i,t[i]) for i in range(8)],[(i,t[i]) for i in range(8,16)])
            self.assertEqual(pred,t);self.assertEqual(seq,(0,));self.assertLessEqual(cost,20)
    def test_budget(self):
        for mode in ('cold','replay','placebo','library','hybrid'):
            ops=domains()['grid49'];a=Agent(ops,mode,1,1)
            _,_,t,ob,va=make_tasks(ops,1234)[0]
            seq,pred,c,_,_=a.solve([(x,t[x]) for x in ob],[(x,t[x]) for x in va])
            self.assertLessEqual(c,1)
if __name__=='__main__':unittest.main()
