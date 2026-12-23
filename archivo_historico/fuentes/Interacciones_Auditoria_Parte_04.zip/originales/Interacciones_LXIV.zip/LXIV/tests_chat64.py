import unittest
from chat64 import Chat,ExactCache
class MockSelector:
 def plan(self,question,titles,bodies,approved):return dict(prompt='short',indices=[0])
class Test(unittest.TestCase):
 def setUp(self):
  self.calls=[]
  def g(p):self.calls.append(p);return dict(answer='Paris',input=len(p),output=1,margin=9.)
  self.c=Chat(g,len,selector=MockSelector())
 def ask(self,scope=('a','read','v1'),mode='full',**kw):return self.c.ask('Capital of France?',['France','UK'],['Paris','London'],scope=scope,mode=mode,approved=True,**kw)
 def test_cache(self):
  a=self.ask();b=self.ask();self.assertEqual(len(self.calls),1);self.assertEqual(b['input'],0);self.assertEqual(a['answer'],b['answer'])
 def test_tenant(self):
  self.ask();self.ask(('b','read','v1'));self.assertEqual(len(self.calls),2)
 def test_acl(self):
  self.ask();self.ask(('a','other','v1'));self.assertEqual(len(self.calls),2)
 def test_version(self):
  self.ask();self.ask(('a','read','v2'));self.assertEqual(len(self.calls),2)
 def test_full_cache_priority(self):
  self.ask();b=self.ask(mode='adaptive');self.assertEqual(b['mode'],'full');self.assertEqual(b['input'],0)
 def test_cascade_cost(self):
  b=self.ask(mode='adaptive',margin_threshold=10);self.assertEqual(b['mode'],'expanded');self.assertEqual(len(b['calls']),2);self.assertEqual(b['input'],sum(map(len,self.calls)))
 def test_reduced(self):
  b=self.ask(mode='adaptive');self.assertEqual(b['mode'],'reduced');self.assertEqual(b['input'],5)
 def test_approval(self):
  b=self.c.ask('q',['A'],['B'],scope=('a','read','v1'),mode='adaptive');self.assertEqual(b['mode'],'full')
if __name__=='__main__':unittest.main()
