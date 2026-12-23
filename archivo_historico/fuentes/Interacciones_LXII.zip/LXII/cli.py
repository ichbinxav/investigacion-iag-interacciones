"""One JSON object per line, offline. No telemetry or persistent user logs."""
import sys,json,argparse
from sdk import Core
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--approved',action='store_true',help='Use only for an approved domain or offline shadow replay')
 p.add_argument('--cap',type=int)
 args=p.parse_args()
 if args.cap is not None and args.cap<=0:p.error('Specify a positive limit')
 c=Core()
 for i,line in enumerate(sys.stdin):
    try:
        item=json.loads(line);q=item['question'];docs=item['documents']
        if not isinstance(q,str) or not isinstance(docs,list) or not 1<=len(docs)<=100:raise ValueError()
        titles=[d['title'] for d in docs];bodies=[d['body'] for d in docs]
        if not all(isinstance(s,str) for s in titles+bodies):raise ValueError()
        if sum(map(len,titles+bodies))+len(q)>250000:raise ValueError()
        r=c.plan(q,titles,bodies,args.approved,args.cap)
    except (ValueError,TypeError,KeyError,AttributeError):r={'mode':'invalid','prompt':None}
    print(json.dumps(dict(row=i,**r),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
