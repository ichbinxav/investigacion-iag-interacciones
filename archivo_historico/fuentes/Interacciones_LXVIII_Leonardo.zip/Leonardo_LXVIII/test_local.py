import tempfile,unittest,json,gzip
from pathlib import Path
from evaluate import metrics,render,read_lines,choose,load
from optimize_gpu import policy
class Local(unittest.TestCase):
 def test_input(self):
  r=load()
  self.assertEqual(len(r),3205)
  self.assertEqual([s['id'] for s in choose(r,64)],[s['id'] for s in choose(list(reversed(r)),64)])
  self.assertTrue(all(isinstance(render(s,'B'),str) for s in r[:64]))
 def test_metrics(self):
  self.assertEqual(metrics('The Paris!','paris'),(1,1.0))
  self.assertEqual(metrics('Paris France','Paris'),(0,2/3))
 def test_read(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'a.jsonl';raw=b'{"id":"a"}\n{"id":'
   p.write_bytes(raw)
   self.assertEqual(len(read_lines(p)),1);self.assertEqual(p.read_bytes(),raw)
   self.assertEqual(len(read_lines(p,repair=True)),1);self.assertEqual(p.read_bytes(),b'{"id":"a"}\n')
   self.assertEqual(len(list(Path(d).glob('*.partial.*'))),1)
 def test_retry_charged(self):
  a=dict(input=100,output=2,em=1,mean_logp=-.1,min_logp=-.2)
  b=dict(input=20,output=1,em=0,mean_logp=-2,min_logp=-4)
  r=policy({'k':b},{'k':a},['k'],-1)
  self.assertEqual((r['cost'],r['lost'],r['retry']),(123,0,1))
if __name__=='__main__':unittest.main()
